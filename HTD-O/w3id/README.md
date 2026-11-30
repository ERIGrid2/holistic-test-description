# w3id.org registration for HTD-O

The HTD-O IRIs (`https://w3id.org/erigrid/htd-o#` and the ontology, module, version and schema IRIs) are w3id.org
permanent identifiers. They have been used since the OSMSES 2026 draft (v0.1) but are **not registered yet**: today
they do not resolve. `erigrid/` here is the directory to add to w3id.org:

1. Fork https://github.com/perma-id/w3id.org.
2. Copy `erigrid/.htaccess` and `erigrid/README.md` into the fork as `erigrid/` (fill in the contacts in
   `README.md` first: w3id.org needs a maintainer it can reach).
3. Open a pull request ("Add /erigrid: ERIGrid ontologies (HTD-O)").

The redirects point at this repository's `master` branch and, for version IRIs, at the git tag `htd-o-v<version>`
(e.g. `htd-o-v0.2.0`). So they work once the `HTD-O` folder is on `master`, and a version IRI once its tag exists.

Other ERIGrid vocabularies (e.g. the system configuration ontology SCM-O, also `https://w3id.org/erigrid/scm-o#`
since the OSMSES 2026 draft) can be added to the same `erigrid/.htaccess` later.
