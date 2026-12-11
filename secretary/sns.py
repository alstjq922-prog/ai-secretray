"""SNS 모니터링 비서.
페이스북은 외부 수집이 막혀 있어 '언론이 인용한 SNS 발언'(네이버 뉴스)과 네이버 블로그로 파악한다.
- name이 있으면 이름으로, 없으면 직책(key 또는 role)으로 검색한다. 직책 검색은 개각·선거로 사람이 바뀌어도 그대로 동작한다.
- 중요도(tier)별로 검색 주기가 다르다(config의 sns.tier_minutes). 인원이 많아도 네이버 하루 한도를 넘지 않게 하기 위함.
- tier_times에 적은 등급은 주기 대신 정해진 시각(브리핑 직전)에만 검색한다 → 브리핑에 빠짐없이 들어가면서 비용은 줄어듦.
- 한 번에 Claude에 넘기는 기사는 max_items건까지(중요 등급·최신 기사부터). 넘친 기사는 다음 실행으로 넘긴다."""
from datetime import datetime, timedelta

from .common import (COMMON_RULES, COVERAGE_RULES, FOLLOWUP_SHAPE, apply_coverage, ask_claude, dedupe,
                     drop_keywords, items_for_prompt, now, prev_for_prompt, search_many, within)

SHAPE = {
    "reports": [{
        "idx": int,
        "person": str,
        "priority": ("상", "중", "하"),
        "region": ("화성", "경기", "전국"),
        "stance": ("민주당 입장", "민주당 비판", "중립"),
        "summary": str,
        "why": str,
        "related": [int],
    }],
    "followups": FOLLOWUP_SHAPE,
}
JITTER_MIN = 3


def label(p):
    """기사에서 찾을 말: 이름이 있으면 이름, 없으면 검색용 직책."""
    return p.get("name") or p.get("key") or p["role"]


def latest_time(times):
    """정해진 시각(예: 07:30) 중 지금 기준 가장 최근 것."""
    t = now()
    cands = []
    for day in (t - timedelta(days=1), t):
        for hm in times:
            h, m = map(int, str(hm).split(":"))
            cands.append(day.replace(hour=h, minute=m, second=0, microsecond=0))
    return max(x for x in cands if x <= t)


def due_tiers(c, state):
    """검색할 차례가 된 등급 목록. 등급별 마지막 검색 시각은 state에 있다."""
    tiers = []
    times = {int(k): v for k, v in (c.get("tier_times") or {}).items()}
    for tier, minutes in c["tier_minutes"].items():
        tier = int(tier)
        last = state.get(str(tier))
        if tier in times:  # 정해진 시각에만
            due = not last or datetime.fromisoformat(last) < latest_time(times[tier])
        else:
            due = not last or now() - datetime.fromisoformat(last) >= timedelta(minutes=minutes - JITTER_MIN)
        if due:
            tiers.append(tier)
    return tiers


def run(cfg, seen, state, prev):
    c = cfg["sns"]
    tiers = due_tiers(c, state)
    people = [p for p in c["people"] if p.get("tier") in tiers and (p.get("name") or p.get("key") or p.get("role"))]
    reports = _run(c, people, seen, prev, state) if people or state.get("pending") else []
    state.update({str(t): now().isoformat() for t in tiers})  # 성공했을 때만 기록(실패하면 다음 실행 때 다시 검색)
    return reports


def _run(c, people, seen, prev, state):
    queries = []
    for p in people:
        queries += [(f"{label(p)} {w}", {"who": label(p)}) for w in c["news_words"]]
    raw = search_many("news", queries, display=20) if queries else []
    blogs = [p for p in people if p.get("blog_id") and p.get("name")]
    if blogs:
        for it in search_many("blog", [(p["name"], {"who": p["name"], "blog_id": p["blog_id"]}) for p in blogs], display=30):
            if it["blog_id"] in it["blog"]:
                it["source"] = "본인 블로그"
                raw.append(it)

    tier_of = {label(p): p.get("tier", 3) for p in c["people"]}
    items = [it for it in raw if within(it, c["hours"]) and it["who"] in it["title"] + it["desc"]]
    items = drop_keywords(items, c["exclude_words"])
    # 지난번에 한도를 넘겨 못 본 기사를 함께 본다(그 등급을 이번에 검색하지 않아도 빠지지 않게)
    items = dedupe(items + [it for it in state.get("pending", []) if within(it, c["hours"])], seen)
    # 중요 등급 → 최신 기사 순으로 정렬해 한도만큼 Claude에 넘김
    items.sort(key=lambda it: it.get("date") or "", reverse=True)
    items.sort(key=lambda it: tier_of.get(it.get("who"), 3))
    cap = c.get("max_items", 80)
    # Claude 분석이 실패해도 다음 실행 때 다시 보도록, 성공하기 전까지는 전부 대기 목록에 둔다
    state["pending"] = items[:cap + 200]
    items, overflow = items[:cap], items[cap:cap + 200]
    if overflow:
        print(f"  기사 {len(overflow)}건은 한도({cap}건)를 넘어 다음 실행으로 넘김")
    if not items:
        return []

    whos = {it.get("who") for it in items}
    roster = "\n".join(f"- {label(p)}: {p['role']} (중요도 {p['tier']})" for p in c["people"] if label(p) in whos)
    system = COMMON_RULES + (
        "\n[SNS 모니터링 비서] 정치인 SNS 발언 보도·블로그 글 중 '쟁점이 되거나 반드시 알아야 할 것'만 고른다. "
        "단순 행사 참석·축하·인사·홍보성 글은 제외한다. 같은 발언을 다룬 여러 기사는 하나만 고른다. "
        "직책으로만 적힌 대상은 기사 속 현직자의 발언만 해당하며, person에는 기사에 나온 이름과 직책을 적는다. "
        "priority: 인물 중요도와 사안 민감도(정쟁, 화성·경기 영향, 언론 확산 가능성)를 함께 판단. "
        "stance: 민주당 입장 대변이면 '민주당 입장', 민주당·민주당 소속 인사를 비판하면 '민주당 비판'. "
        "summary는 누가 무엇을 말했는지 1~2문장, why는 내가 알아야 하는 이유 1문장. 고를 것이 없으면 빈 배열."
        + COVERAGE_RULES
    )
    user = (f"[모니터링 대상]\n{roster}\n\n[이미 보고한 사안]\n{prev_for_prompt(prev)}"
            f"\n\n[수집 목록]\n{items_for_prompt(items, limit=cap)}")
    out = ask_claude(system, user, SHAPE)
    state["pending"] = overflow

    reports = []
    for r in apply_coverage(out, items, prev):
        src = r.pop("src")
        reports.append({**r, "title": src["title"], "link": src["link"], "date": src["date"], "source": src["source"]})
    seen.update(it["link"] for it in items)
    return reports
