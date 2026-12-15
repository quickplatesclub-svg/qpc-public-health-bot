# QPC public health bot

GitHub Actions checks the public QPC website and aggregate RSS feed twice per
hour. A separate workflow audits public RSS repetition every six hours. GitHub
does not call the private bot control plane or its recovery endpoints: UptimeRobot
checks bot health and Make runs bounded recovery. Supabase keeps the source jobs,
repetition guard, and daily budgets. This assigns each external provider a
specific job instead of running every bot at every provider.

The public health workflow fails on a bad response or invalid feed. Two
consecutive operational failures open one public incident issue; a successful
check closes it. Manual test runs never
open an issue. A monthly empty commit records repository activity to reduce
the risk of GitHub disabling the scheduled workflow after prolonged inactivity.
The first scheduled run and long-term schedule retention still need to be
observed.

The monitor cannot repair the public web deployment. It does not replace the
dedicated repetition guardian or guarantee that GitHub schedules run at an
exact minute. GitHub may delay or drop runs.

The workflow also runs when its main branch changes and can be started manually
from the Actions tab. The optional `exercise_keepalive` input tests the monthly
repository activity job.

`repetition-audit.yml` is a separate, read-only bot. Every six hours it checks
the aggregate feed and all five public magazine feeds for repeated entries within one feed and the same
normalized title on distinct article URLs. It creates one incident after two
consecutive operational failures and closes it after recovery. It also runs on
push and on manual dispatch. The check sees only recent public RSS entries; the
private prepublication title claim and Supabase repetition audit remain the
actual publication safeguards.
