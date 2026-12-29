# COPR runs: make -f .copr/Makefile srpm outdir=... spec=...
# This step has network access; the RPM build after it does not.
# Locally:   make -f .copr/Makefile srpm outdir=out
spec   ?= shirusu.spec
outdir ?= .
commit := $(shell awk '$$1=="%global" && $$2=="commit" {print $$3}' shirusu.spec)
short  := $(shell echo $(commit) | cut -c1-7)
url    := https://github.com/MezaCode/shirusu/archive/$(commit)/shirusu-$(commit).tar.gz

.PHONY: srpm
srpm:
	command -v cargo rpmbuild xz curl >/dev/null && test -e /usr/lib/rpm/macros.d/macros.cargo || \
	    dnf -y install cargo cargo-rpm-macros rpm-build xz tar curl
	set -e; work=$$(mktemp -d); trap 'rm -rf "$$work"' EXIT; \
	curl -fL -o "$$work/shirusu-$(commit).tar.gz" "$(url)"; \
	tar -C "$$work" -xf "$$work/shirusu-$(commit).tar.gz"; \
	(cd "$$work/shirusu-$(commit)" && cargo vendor --locked vendor >/dev/null && \
	    tar -cJf "$$work/shirusu-$(short)-vendor.tar.xz" vendor); \
	mkdir -p "$(outdir)"; \
	rpmbuild -bs --define "_sourcedir $$work" --define "_srcrpmdir $(outdir)" "$(spec)"
