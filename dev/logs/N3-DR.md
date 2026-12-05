# N3-DR review of the 19 package-map lines for the D4 run; approved

Lanes: DR.

## Lane DR

## tools/man-check/packages.txt: approved

Scope: the 19 tool lines added after line 43 (uname through trace-cmd). I read every cited page myself by HTTPS GET (curl, read only) and compared it with each package name. Lines 1 to 44 are unchanged (git diff shows 93 added lines, 0 removed). No tool was added. No edit was made to the file.

### product_id=2609 check
Page read: https://scc.suse.com/api/package_search/products. Entry id 2609 is name SUSE Linux Enterprise Server, identifier SLES/15.6/x86_64, type base, version 15 SP6. So product_id=2609 is SLE 15 SP6, which matches the image SLE BCI 15.6: true.

### Rows (one per tool and family)
| Tool | Family | Package | Page read | True or false |
|---|---|---|---|---|
| uname | rhel | coreutils | AlmaLinux 10 BaseOS primary.xml.gz (repo.almalinux.org/almalinux/10/BaseOS/x86_64/os), /usr/bin/uname | true |
| uname | sles | coreutils | SCC package_search product_id=2609 query=coreutils: a package of that name is listed for SLE 15 SP6 (module only, see notes) | true |
| uname | debian | coreutils | Debian trixie Contents-amd64.gz, /usr/bin/uname | true |
| zgrep | rhel | gzip | AlmaLinux 10 BaseOS primary.xml.gz (repo.almalinux.org/almalinux/10/BaseOS/x86_64/os), /usr/bin/zgrep | true |
| zgrep | sles | gzip | SCC package_search product_id=2609 query=gzip: a package of that name is listed for SLE 15 SP6 (module only, see notes) | true |
| zgrep | debian | gzip | Debian trixie Contents-amd64.gz, /usr/bin/zgrep (gzip,zutils) | true |
| zcat | rhel | gzip | AlmaLinux 10 BaseOS primary.xml.gz (repo.almalinux.org/almalinux/10/BaseOS/x86_64/os), /usr/bin/zcat | true |
| zcat | sles | gzip | SCC package_search product_id=2609 query=gzip: a package of that name is listed for SLE 15 SP6 (module only, see notes) | true |
| zcat | debian | gzip | Debian trixie Contents-amd64.gz, /usr/bin/zcat (gzip,zutils) | true |
| less | rhel | less | AlmaLinux 10 BaseOS primary.xml.gz (repo.almalinux.org/almalinux/10/BaseOS/x86_64/os), /usr/bin/less | true |
| less | sles | less | SCC package_search product_id=2609 query=less: a package of that name is listed for SLE 15 SP6 (module only, see notes) | true |
| less | debian | less | Debian trixie Contents-amd64.gz, /usr/bin/less | true |
| file | rhel | file | AlmaLinux 10 BaseOS primary.xml.gz (repo.almalinux.org/almalinux/10/BaseOS/x86_64/os), /usr/bin/file | true |
| file | sles | file | SCC package_search product_id=2609 query=file: a package of that name is listed for SLE 15 SP6 (module only, see notes) | true |
| file | debian | file | Debian trixie Contents-amd64.gz, /usr/bin/file | true |
| modinfo | rhel | kmod | AlmaLinux 10 BaseOS primary.xml.gz (repo.almalinux.org/almalinux/10/BaseOS/x86_64/os), /usr/sbin/modinfo | true |
| modinfo | sles | kmod | SCC package_search product_id=2609 query=kmod: a package of that name is listed for SLE 15 SP6 (module only, see notes) | true |
| modinfo | debian | kmod | Debian trixie Contents-amd64.gz, /usr/sbin/modinfo | true |
| modprobe | rhel | kmod | AlmaLinux 10 BaseOS primary.xml.gz (repo.almalinux.org/almalinux/10/BaseOS/x86_64/os), /usr/sbin/modprobe | true |
| modprobe | sles | kmod | SCC package_search product_id=2609 query=kmod: a package of that name is listed for SLE 15 SP6 (module only, see notes) | true |
| modprobe | debian | kmod | Debian trixie Contents-amd64.gz, /usr/sbin/modprobe | true |
| pahole | rhel | dwarves | AlmaLinux 10 AppStream primary.xml.gz (repo.almalinux.org/almalinux/10/AppStream/x86_64/os), /usr/bin/pahole | true |
| pahole | sles | dwarves | SCC package_search product_id=2609 query=dwarves: a package of that name is listed for SLE 15 SP6 (module only, see notes) | true |
| pahole | debian | pahole | Debian trixie Contents-amd64.gz, /usr/bin/pahole | true |
| make | rhel | make | AlmaLinux 10 BaseOS primary.xml.gz (repo.almalinux.org/almalinux/10/BaseOS/x86_64/os), /usr/bin/make | true |
| make | sles | make | SCC package_search product_id=2609 query=make: a package of that name is listed for SLE 15 SP6 (module only, see notes) | true |
| make | debian | make | Debian trixie Contents-amd64.gz, /usr/bin/make (make,make-guile) | true |
| gcc | rhel | gcc | AlmaLinux 10 AppStream primary.xml.gz (repo.almalinux.org/almalinux/10/AppStream/x86_64/os), /usr/bin/gcc | true |
| gcc | sles | gcc | SCC package_search product_id=2609 query=gcc: a package of that name is listed for SLE 15 SP6 (module only, see notes) | true |
| gcc | debian | gcc | Debian trixie Contents-amd64.gz, /usr/bin/gcc | true |
| rpmbuild | rhel | rpm-build | AlmaLinux 10 AppStream primary.xml.gz (repo.almalinux.org/almalinux/10/AppStream/x86_64/os), /usr/bin/rpmbuild | true |
| rpmbuild | sles | rpm-build | SCC package_search product_id=2609 query=rpm-build: a package of that name is listed for SLE 15 SP6 (module only, see notes) | true |
| rpmbuild | debian | rpm | Debian trixie Contents-amd64.gz, /usr/bin/rpmbuild | true |
| perf | rhel | perf | AlmaLinux 10 AppStream primary.xml.gz (repo.almalinux.org/almalinux/10/AppStream/x86_64/os), /usr/bin/perf | true |
| perf | sles | perf | SCC package_search product_id=2609 query=perf: a package of that name is listed for SLE 15 SP6 (module only, see notes) | true |
| perf | debian | linux-perf | Debian trixie Contents-amd64.gz, /usr/bin/perf | true |
| trace-cmd | rhel | trace-cmd | AlmaLinux 10 BaseOS primary.xml.gz (repo.almalinux.org/almalinux/10/BaseOS/x86_64/os), /usr/bin/trace-cmd | true |
| trace-cmd | sles | trace-cmd | SCC package_search product_id=2609 query=trace-cmd: a package of that name is listed for SLE 15 SP6 (module only, see notes) | true |
| trace-cmd | debian | trace-cmd | Debian trixie Contents-amd64.gz, /usr/bin/trace-cmd | true |
| debugedit | rhel | debugedit | AlmaLinux 10 AppStream primary.xml.gz (repo.almalinux.org/almalinux/10/AppStream/x86_64/os), /usr/bin/debugedit | true |
| debugedit | debian | debugedit | Debian trixie Contents-amd64.gz, /usr/bin/debugedit | true |
| dnf | rhel | dnf | AlmaLinux 10 BaseOS primary.xml.gz (repo.almalinux.org/almalinux/10/BaseOS/x86_64/os), /usr/bin/dnf | true |
| dnf | debian | dnf | Debian trixie Contents-all.gz, /usr/bin/dnf | true |
| debuild | debian | devscripts | Debian trixie Contents-all.gz, /usr/bin/debuild | true |
| dh_strip | debian | debhelper | Debian trixie Contents-all.gz, /usr/bin/dh_strip | true |
| dpkg-buildflags | debian | dpkg-dev | Debian trixie Contents-all.gz, /usr/bin/dpkg-buildflags | true |
| find-debuginfo | * | none | rpm-4.14.3-release raw scripts/find-debuginfo.sh (HTTP 200, script header) and Makefile.am (rpmconfig_SCRIPTS += scripts/find-debuginfo.sh); SCC query=find-debuginfo returns no package; SCC rpm-build version 4.14.3 | true |

### Omitted or none entries (no name given, nothing to remove)
- debugedit sles: SCC query=debugedit returns 0 packages. The comment says not checked: true.
- dnf sles: SCC query=dnf lists dnf only under SUSE Package Hub 15 SP6, no SLES module: true.
- debuild, dh_strip, dpkg-buildflags rhel and sles: SCC returns 0 packages for each; the rhel comments say not checked and no AlmaLinux page was found naming a package: true.
- pahole sles comment: https://packagehub.suse.com/packages/dwarves/ text read: the dwarves suite includes pahole: true. SCC lists dwarves 1.25 under Basesystem Module 15 SP6.

### Notes and what stays unchecked
- SLES rows: the SCC page proves the package name exists for SLE 15 SP6 (product 2609). It lists no file contents, so which binary a SLES package carries is not shown on it, except pahole in dwarves by the Package Hub page. The names are the same as the rhel names, which the AlmaLinux metadata confirms with file lists. I kept them as written; an SLES membership claim beyond the name is not made by the file.
- Module placement from SCC: rpm-build, perf and trace-cmd are under Development Tools Module 15 SP6 (rpm-build also under SLES LTSS); coreutils, gzip, less, file, kmod, dwarves, make, gcc under Basesystem Module 15 SP6. The map format only needs the package name. Whether the BCI image has those modules enabled is not checked.
- Debian rows: the usr/bin and usr/sbin paths in Contents-amd64.gz and Contents-all.gz list the names given. uname, less, file, kmod, make, gcc, trace-cmd are exact. rpmbuild is in package rpm (not rpm-build), perf in linux-perf, pahole in pahole: all match the lines.
- rhel rows: coreutils and coreutils-single both list /usr/bin/uname; the line gives coreutils. Both are valid; kept.
- find-debuginfo: the none comment says find-debuginfo.sh in rpm 4.14.3. Upstream tag rpm-4.14.3-release has scripts/find-debuginfo.sh installed to rpmconfigdir, and SCC rpm-build is version 4.14.3. The upstream tag is not the SUSE package, so the SLE file list is not shown; the line says it is not a package command, which holds.
- The cited Contents URLs and metadata files are large and were not stored in the repo; the read copies under /tmp/opencode/N3-DR/w are removed at the end.

### Checks run
- python3 -B tools/test_man.py: exit 0 (8 tests OK).
- tools/check-man --offline --cards-dir /tmp/opencode/D4-cards/deck/cards --out /tmp/opencode/N3-DR/after: exit 0 (wrote after.json and after.md; dry run, cards unchanged).

### Audit
No claim changed, so no audit row.

Result: all 46 package names and the one none line confirmed true; no edit.

trial: claims=47 agree=47 disagree=0 cannot-run=0

lane-cost: in=60000 out=9000 (estimate)

STATUS: DONE
cost: in=60000 out=9000 (sum of the lane estimates)
