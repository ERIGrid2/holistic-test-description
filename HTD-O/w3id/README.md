# w3id.org registration for HTD-O

The HTD-O IRIs (`https://w3id.org/htd-o#` and the ontology, module, version and schema IRIs) are w3id.org permanent
identifiers. They are **not registered yet**: today they do not resolve. `htd-o/` here is the directory to add to
w3id.org:

1. Fork https://github.com/perma-id/w3id.org.
2. Copy `htd-o/.htaccess` and `htd-o/README.md` into the fork as `htd-o/`.
3. Open a pull request ("Add /htd-o: Holistic Test Description ontology").

The redirects point at this repository's `master` branch and, for version IRIs, at the git tag `htd-o-v<version>`
(e.g. `htd-o-v0.2.0`). So they work once the `HTD-O` folder is on `master`, and a version IRI once its tag exists.

The OSMSES 2026 draft (v0.1) used the namespace `https://w3id.org/erigrid/htd-o#`, which was never registered;
`htdo.migrate` rewrites it to `https://w3id.org/htd-o#`.
