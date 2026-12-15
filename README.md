# QPC public health bot

Independent GitHub Actions monitor for the public QPC website, RSS feed, and
the two bot control planes. It checks twice per hour, fails the run on a bad
response or invalid feed, and uses a Supabase publishable JWT stored as a GitHub
secret. When a control-plane health check returns 503, it calls its bounded
recovery endpoint once and rechecks health. Database-side slot and daily limits
prevent repeated recovery work. Two consecutive operational failures open one
public incident issue; a successful check closes it. Manual test runs never
open an issue. A monthly empty commit records repository activity to reduce
the risk of GitHub disabling the scheduled workflow after prolonged inactivity.
The first scheduled run and long-term schedule retention still need to be
observed.

The monitor can trigger existing bot recovery but cannot repair the public web
deployment. It does not replace the dedicated repetition guardian or guarantee
that GitHub schedules run at an exact minute. GitHub may delay or drop runs.

The workflow also runs when its main branch changes and can be started manually
from the Actions tab. Its optional
`exercise_recovery` input tests both recovery calls without changing health
state; the database guards still enforce their normal limits. The optional
`exercise_keepalive` input tests the monthly repository activity job.

`repetition-audit.yml` is a separate, read-only bot. Every six hours it checks
the aggregate feed and all five public magazine feeds for repeated entries within one feed and the same
normalized title on distinct article URLs. It creates one incident after two
consecutive operational failures and closes it after recovery. It also runs on
push and on manual dispatch. The check sees only recent public RSS entries; the
private prepublication title claim and Supabase repetition audit remain the
actual publication safeguards.
