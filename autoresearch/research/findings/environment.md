# Benchbase capabilities

Benchbase has Python 3.14, Node 24, Git, gh, Docker 29.9.2, Chromium and an existing Frappe v16 development bench. The activation script exposes Bench, MariaDB client tools and Redis. The local MariaDB and Redis services started, and the development site's HTTP and realtime probes passed.

The installed development site is `bp_test_site` at loopback port 3000. Use separate synthetic `bp_ar_*` sites for two-arm tests. PostgreSQL was not provisioned. Full Docker lab provisioning and VPN trials require an isolated control-plane and representative templates. The log replay benchmark does not need deployed lab containers.

The Codex GitHub Connector had write access after repository selection. The remote autonomous branch was created from the verified stable tip. GitHub reported branch protection and native auto-merge disabled at bootstrap. The configured Cloud portal is SSH.

The first disposable test bench needs a bench build with dependencies installed before the full regression suite can pass fixture and asset setup. Reusing the shared Frappe manifest cleared the original setup error. The remaining fail-fast diagnostic expected the built BenchPress landing bundle. The focused deploy-log suite returned 9 passing tests.
