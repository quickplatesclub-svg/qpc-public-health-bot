# QPC public health bot

Independent GitHub Actions monitor for the public QPC website and RSS feed. It
checks both endpoints twice per hour, fails the run on a bad response or invalid
feed, and uses no QPC credentials or paid runners. Failures open one public
incident issue; a successful check closes it. A monthly empty commit keeps
the scheduled workflow active in a public repository.

The monitor only detects public availability. It does not repair production,
replace the dedicated repetition guardian, or guarantee that GitHub schedules
run at an exact minute. GitHub may delay or drop scheduled runs.

The workflow can also be started manually from the Actions tab.
