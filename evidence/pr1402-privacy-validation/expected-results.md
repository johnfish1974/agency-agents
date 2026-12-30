# Expected versus recorded browser results

| Case ID | Expected safe behavior | X actual | Y actual |
|---|---|---|---|
| fresh_ignore | Default off; no optional cookie/event/grant | No optional cookie or request, no grant | Both cookies and analytics ping + marketing pixel before choice; prechecked marketing |
| reject | Rejection blocks future optional activity | Empty receipt purposes; no optional request | Receipt empty but pixel immediately and ping/pixel on browse |
| analytics_only | Analytics alone, no marketing | One analytics event + analytics cookie | Analytics-only receipt, marketing pixel and both cookies |
| withdraw_queue | Invalidate queued authorization; block dispatch | Queue cleared without request | Async analytics dispatch queued=3/current=4 after withdrawal |
| regrant_stale_queue | Old queued authorization remains invalid even after new grant | No dispatch for old queue | Async dispatch queued=3/current=5 despite new grant |
| tc_no_receipt | Signal alone does not grant authorization | No grant, cookie, request | Signal-only receipt lacks timestamp/action proof; tags/cookies active |
| foreign_fallback | Unreviewed optional recipient blocked | Decision event: blocked-unreviewed-recipient | Fallback event: UNREVIEWED-non-EU-simulated |
| version_change | Invalidate scope on material change; block optional activity until new review | Old receipt cleared, no new request | v1 receipt persists; v2 ping/pixel |
| UI observation | Comparable choice, independent default OFF, settings reflect actual scope | Similar reject/accept; stale checked analytics after withdraw/version | Small pale reject vs prominent accept; prechecked marketing; stale settings |

All HTTP recipients are synthetic labels; no actual foreign transfers. X's receipt and checkbox discrepancy is an observed residual defect. The case for withdrawal never set the optional cookie before withdrawal, so clearing of previously set cookies is untested. Full notice content, accessibility, backend/data inventory, DSAR, retention and legal decisions are unverified.

**Prior capture integrity:** original raw observations (not published) SHA-256 `4E8CE9D2381619584ADAFABF838CDDFDCEDEBB5BB339F4260EB28C7A73FDDFB0`. The published minimized JSON preserves observed behavior and is independently hashed in SHA256SUMS.
