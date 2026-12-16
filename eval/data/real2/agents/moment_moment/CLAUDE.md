### AGENTS.md

# Agent Instructions

## Project Context

This is the maintained Moment.js 2.x codebase. It provides a dependency-free
date and time API with a large locale catalog and a long compatibility history.
Favor small, conservative changes that preserve public behavior, package shape,
and legacy consumers. Do not modernize syntax, metadata, or distribution formats
unless the task specifically requires it.

Development tooling uses the Node and pnpm versions declared in `package.json`.
The published library has a much broader runtime target; tooling requirements
must not leak into shipped code.

## Working In The Repository

Run `pnpm install` to set up the development dependencies.

Authoritative implementation code lives under `src/`. Core behavior is split
across `src/lib`, while locale definitions live in `src/locale`. Tests mirror
that distinction under `src/test/moment` and `src/test/locale`. Add regression
coverage near the behavior being changed and follow the style of neighboring
tests.

The root `moment.js`, `locale/`, `dist/`, `min/`, and parts of legacy package
metadata are generated release artifacts. Do not edit them by hand or include
regenerated output in ordinary pull requests. `pnpm release` intentionally
rewrites these committed files and should only be run for release preparation
or when a task explicitly requires generated artifacts. `build/` and
`coverage/` are disposable local output.

Type declarations remain handwritten and support old TypeScript consumers.
Keep `moment.d.ts` parseable by TypeScript 1.8 and preserve the separate modern
declarations in `ts3.1-typings`.

## Validation

Use `pnpm test -- --only=<test>` for focused test runs while developing, then
run `pnpm validate` before finishing. Run `pnpm test:typescript` whenever
declarations, module resolution, package contents, or public APIs may be
affected. Build and release tooling changes should also be checked with
`pnpm build` and the relevant release-specific command; avoid a full release
build merely as a generic test.

## Code Conventions

Match surrounding code instead of introducing a new style. Source and tests are
linted as ES2015 and retain compatibility-oriented patterns such as `var` and
the enforced `one-var` rule. Scripts may use current Node syntax. The standalone
runtime smoke test must remain executable on Node 8, and generated library code
must continue to pass the runtime compatibility workflow.

Moment has no runtime dependencies; do not add one without an explicit design
decision. Preserve CommonJS, browser, locale, declaration, and legacy package
entry points when changing build or packaging behavior. Locale changes require
locale-specific tests and the evidence-based review described in
`CONTRIBUTING.md`.

Keep `AGENTS.md` focused on durable instructions for agents. Contributor-facing
guidance belongs in `CONTRIBUTING.md`, and release procedure belongs in
`RELEASING.md`; update those files when the corresponding behavior changes.

## Reviewing Locale Changes

When reviewing locale changes or locale pull requests, load and follow the
`locale-review` skill in `.agents/skills/locale-review/SKILL.md`. Treat that
skill as the authoritative locale-review workflow.

### CONTRIBUTING.md

# Contributing to Moment.js

Moment.js has been a Linux Foundation-hosted project since joining the JS
Foundation in October 2016. The JS Foundation later merged with the Node.js
Foundation to form the [OpenJS Foundation](https://openjsf.org/), which hosts
the project today.

## Submitting Issues

Before submitting an issue, check the existing issues and make sure it has not
already been reported. Bug reports should include a minimal reproduction with
the exact actual and expected output.

Moment.js is in maintenance mode and is not accepting new features. Use the
provided issue forms for reproducible defects and locale corrections. For usage
questions and other issue categories, follow the links in the issue chooser.

Maintainers assess reports individually and may choose not to fix a valid defect
when compatibility risk, established behavior, severity, or available capacity
outweighs the benefit of a change. Submitting a report does not guarantee that a
code change will be made. Technical modernization is planned and initiated by
maintainers; unsolicited modernization proposals may be closed.

## Read Before Submitting Pull Requests

- **Pull requests to the `master` branch will be closed.** Please submit all
  pull requests to the `develop` branch.
- **You will be required to sign the OpenJS Foundation CLA before your pull
  request can be merged.** The EasyCLA bot will prompt you, or you can
  [sign it now](https://api.easycla.lfx.linuxfoundation.org/v2/repository-provider/github/sign/6354452/235430945/1).
- **Locale translations will not be merged without unit tests.** See
  [the British English unit tests](https://github.com/moment/moment/blob/develop/src/test/locale/en-gb.js)
  for an example.
- **Do not include the minified files in your pull request.** These are
  `moment.js`, `locale/*.js`, `min/*.js`. Don't worry, we'll build them when
  we cut a release.

## Code Organization

Starting from version 2.10.0 the code is placed under `src/`.
`moment.js`, `locale/*.js`, `min/*.js` are generated only on release.

**DO NOT** submit changes to the generated files. Instead, change the source
and test files and run the tests.

- `src/lib/**/*.js` moment core files
- `src/locale/*.js` locale files
- `src/test/moment/*.js` moment core tests
- `src/test/locale/*.js` locale tests

Source files use ES modules, which the build bundles but does not otherwise
transpile for legacy runtimes. Follow the compatibility-oriented style of the
surrounding code, and do not introduce newer JavaScript syntax or built-ins
without confirming that the supported runtimes can execute them.

Moment 2 retains broad runtime compatibility, including best-effort support for
Internet Explorer 8. This is a compatibility goal rather than a guarantee for
every environment; test changes in affected runtimes when practical.

## Setting Up the Development Environment

To contribute, fork the library and install the dependencies. You need
[git](http://git-scm.com/) and
[node](http://nodejs.org/); you might use
[nvm](https://github.com/creationix/nvm) or
[nenv](https://github.com/ryuone/nenv) to install node.

```bash
git clone https://github.com/moment/moment.git
cd moment
npm install --global pnpm@11.22.0
pnpm install
git checkout develop  # all patches against develop branch, please!
pnpm validate         # this runs tests and lint checks
pnpm test:typescript  # this runs TypeScript declaration tests
```

## Changing Locale Files

Locale changes are reviewed first against the latest available data in the
official [Unicode CLDR repository](https://github.com/unicode-org/cldr), which is
the project's preferred baseline. A change that differs from CLDR may still be
accepted when strong evidence shows that CLDR is stale, inaccurate, or does not
reflect the locale's documented convention.

Please describe the convention behind the change and include supporting sources
when available. Useful references include government or institutional style
guides, national standards, language-academy dictionaries, official calendars,
and other evidence of contemporary usage. Sources are requested but not
required; maintainers will independently validate the proposed behavior.
Maintainers are not necessarily native speakers. Locale contributions are
reviewed by a maintainer using the AI-assisted workflow defined in the
[`locale-review` skill](.agents/skills/locale-review/SKILL.md). AI output is not
treated as evidence; review conclusions remain grounded in CLDR and
authoritative external sources.

If the same behavior was previously discussed or a similar change was declined,
address the prior decision and explain what new context or evidence supports
reconsidering it.

Make locale changes in `src/locale/<locale>.js` and add or update the matching
`src/test/locale/<locale>.js` for each distinct form affected. Do not edit the
generated copies under `locale/`, `dist/`, or `min/`; those are regenerated for
releases.

## Development Scripts

Common build and development commands are exposed as package scripts:

- `pnpm validate` Lint the code and run the tests. You should make sure you do
  this before submitting a PR.
- `pnpm test` Run the tests.
- `pnpm test:watch` Run tests in watch mode.
- `pnpm test:coverage` Run tests and generate a coverage report.
- `pnpm test:typescript` Run the TypeScript declaration tests.
- `pnpm lint` Perform syntax and code style checks.
- `pnpm format` Format supported files with Prettier.
- `pnpm hooks:install` Install safeguards against development on `master`.
- `pnpm build` Build the development artifacts in `build/`.
- `pnpm build:custom fr,ru` Build custom locale bundles
  `moment-with-locales.custom.js` and `locales.custom.js` inside `build/umd/min`
  containing just French and Russian.
- `pnpm benchmark compare` Run a benchmark, or omit the name to run all
  benchmarks.
- `pnpm locale:authors list` List locale authors; `mention` formats mentions and
  `find-commenters ISSUE` lists issue participants.

Commands for release preparation and publication are documented in
[RELEASING.md](RELEASING.md).

### README.md

# [Moment.js](https://momentjs.com/)

[![NPM version][npm-version-image]][npm-url]
[![NPM downloads][npm-downloads-image]][npm-downloads-url]
[![MIT License][license-image]][license-url]
[![Coverage Status][coveralls-image]][coveralls-url]
[![FOSSA Status][fossa-badge-image]][fossa-badge-url]

A JavaScript date library for parsing, validating, manipulating, and formatting
dates.

> ⚠️ Moment.js is a legacy project, now in **maintenance mode**. New features
> are not being accepted. For more details, see the
> [latest project status update](https://momentjs.com/news/).

_Thank you._

Moment.js is a project of the [OpenJS Foundation](https://openjsf.org/), which
is part of the [Linux Foundation](https://www.linuxfoundation.org/).

## Resources

- [Documentation](https://momentjs.com/docs/)
- [Changelog](CHANGELOG.md)
- [Stack Overflow](https://stackoverflow.com/questions/tagged/momentjs)
- [Security Policy](SECURITY.md)
- [Threat Model](THREAT_MODEL.md)

## Installation

Install Moment.js using a package manager like npm, yarn, or bun.

```bash
npm install moment
```

## License

Moment.js is an OpenJS Foundation project and is freely distributable under the
terms of the [MIT license][license-url].

<!-- markdownlint-disable MD033 -->
<a href="https://openjsf.org/">
  <picture>
    <source
      media="(prefers-color-scheme: dark)"
      srcset="https://raw.githubusercontent.com/openjs-foundation/artwork/main/openjs_foundation/openjs_foundation-logo-horizontal-color-dark_background.svg">
    <img
      src="https://raw.githubusercontent.com/openjs-foundation/artwork/main/openjs_foundation/openjs_foundation-logo-horizontal-color.svg"
      width="200"
      alt="OpenJS Foundation">
  </picture>
</a>
<!-- markdownlint-enable MD033 -->

Copyright [OpenJS Foundation](https://openjsf.org/) and Moment.js contributors.
All rights reserved. The [OpenJS Foundation](https://openjsf.org/) has registered
trademarks and uses trademarks. For a list of trademarks of the
[OpenJS Foundation](https://openjsf.org/), please see our
[Trademark Policy](https://trademark-policy.openjsf.org/) and
[Trademark List](https://trademark-list.openjsf.org/). Trademarks and logos not
indicated on the
[list of OpenJS Foundation trademarks](https://trademark-list.openjsf.org/) are
trademarks&trade; or registered&reg; trademarks of their respective holders. Use
of them does not imply any affiliation with or endorsement by them.

[The OpenJS Foundation](https://openjsf.org/) |
[AI Coding Assistants Policy][ai-policy] |
[Bylaws](https://bylaws.openjsf.org/) |
[Code of Conduct](https://code-of-conduct.openjsf.org/) |
[Cookie Policy](https://www.linuxfoundation.org/cookies/) |
[Privacy Policy](https://privacy-policy.openjsf.org/) |
[Terms of Use](https://terms-of-use.openjsf.org/) |
[Trademark List](https://trademark-list.openjsf.org/) |
[Trademark Policy](https://trademark-policy.openjsf.org/)

[license-image]: https://img.shields.io/badge/license-MIT-blue.svg?style=flat
[license-url]: LICENSE
[npm-url]: https://npmjs.org/package/moment
[npm-version-image]: https://img.shields.io/npm/v/moment.svg?style=flat
[npm-downloads-image]: https://img.shields.io/npm/dm/moment.svg?style=flat
[npm-downloads-url]: https://npmcharts.com/compare/moment?minimal=true
[coveralls-image]: https://coveralls.io/repos/moment/moment/badge.svg?branch=develop
[coveralls-url]: https://coveralls.io/r/moment/moment?branch=develop
[fossa-badge-image]: https://app.fossa.io/api/projects/custom%2B20126%2Fgithub.com%2Fmoment%2Fmoment.svg?type=shield
[fossa-badge-url]: https://app.fossa.io/projects/custom%2B20126%2Fgithub.com%2Fmoment%2Fmoment?ref=badge_shield
[ai-policy]: https://ai-coding-assistants-policy.openjsf.org/

### RELEASING.md

# Releasing Moment

## Preparing A Release

1. Update the changelog and version with `pnpm release:bump-version x.y.z`.
2. Run `pnpm release` to test the project and update the committed distribution
   files.
3. Review and commit the source, metadata, and generated distribution changes.
4. Ensure the protected source branch is green.
5. Create and push the matching bare version tag, for example `2.31.0`.

Generated files remain committed on the 2.x branch because Bower and other
legacy consumers install directly from Git tags.

## Automated Validation And npm Publication

The release workflow runs for version tags such as `2.31.0`. It:

1. Verifies that the tag is valid SemVer and greater than the release on
   `master`.
2. Verifies that the tag matches `package.json`.
3. Runs lint, runtime tests, and the release build.
4. Verifies that rebuilding does not change the committed distribution files.
5. Builds the npm tarball twice and verifies its SHA-256 reproducibility.
6. Installs and tests the exact tarball, including declarations with TypeScript
   1.8 through 7.
7. Uploads the tarball and checksum as workflow artifacts.
8. Publishes the tested tarball to npm with provenance.
9. Updates the `master` branch to point at the release tag.

Release runs are serialized so each tag is compared with the release that
completed immediately before it.

For a transient failure before npm publication, use GitHub Actions to re-run
the failed jobs or the complete workflow. The re-run retains the original tag
context. If the publish step fails ambiguously, first check whether the version
exists on npm. Do not rerun publication if npm already accepted that immutable
version; investigate and record the completed publication instead.

## Recovering From A Stale Release Tag

If release artifact validation fails for a version tag, npm publication stops
before anything is published. Correct the release commit and replace the tag.
For example, for `2.31.0`:

1. Delete the remote and local tags:

   ```bash
   git push origin --delete 2.31.0
   git tag --delete 2.31.0
   ```

2. Run `pnpm release`, commit the resulting files, and push the corrected
   release commit to its source branch.
3. Recreate and push the tag from the corrected commit:

   ```bash
   git tag 2.31.0
   git push origin 2.31.0
   ```

Alternatively, move the existing tag after committing the correction:

```bash
git tag --force 2.31.0
git push --force origin refs/tags/2.31.0
```

Do not force-update a protected tag. If repository policy prevents deleting or
moving the tag, ask a repository administrator for assistance or release a new
version instead.

### SECURITY.md

# Security Policy

## Reporting a Vulnerability

Please report security issues **privately** using GitHub's
**Report a vulnerability** form on this repository (Security tab).

**Do not** file public GitHub issues for security problems.

When reporting, please include:

- Affected project/repo and version(s)
- Impact and component(s) involved
- Reproduction steps or PoC (if available)
- Your contact and preferred credit name

If you do not receive an acknowledgement of your report within **6 business
days**, or if you cannot find a private security contact for the project, you
may **escalate to the OpenJS Foundation CNA** at
`security@lists.openjsf.org`.

If the project acknowledges your report but does not provide any further
response or engagement within **14 days**, escalation is also appropriate.

## Threat Model

The [Moment.js Threat Model](THREAT_MODEL.md) defines what is and is not
considered a security vulnerability in Moment. Please review it before reporting.
Reports that fall outside the threat model, for example issues that require the
application to pass untrusted input into Moment's global state setters, or to
pass unvalidated or unbounded locale names or format strings into Moment's
resolution and formatting APIs, are handled as robustness improvements rather
than security advisories.

## Coordination & Disclosure

We follow coordinated vulnerability disclosure:

- We will acknowledge and assess every report.
- We will address critical security concerns affecting Moment.js. For other
  reports, remediation depends on severity, impact, practical mitigations,
  compatibility risk, and maintainer capacity. A report may result in a fix,
  mitigation, documentation, or no code change.
- We aim to provide status updates at reasonable intervals while a report is
  under active review or remediation.
- We will publish a security advisory (and **CVE via the OpenJS Foundation CNA
  when applicable**) when coordinated disclosure is warranted. We credit
  reporters by default unless you request otherwise.

### THREAT_MODEL.md

# The Moment.js Threat Model

Moment is a date and time library that operates within the same trust boundary
as the code that calls it. This document defines what Moment trusts and does not
trust. A report is in scope only when Moment itself violates its documented
behavior, or fails to maintain integrity, confidentiality, or availability under
standard usage. Vulnerabilities that require compromising a trusted element,
such as the JavaScript runtime, the host environment, or developer controlled
input, are out of scope. Because Moment maintains process global state by
design, reports that depend on an application routing untrusted input into that
global state are treated as application responsibilities, and genuine internal
hardening gaps are addressed as robustness improvements rather than as security
advisories.

> [!NOTE]
> Moment is a legacy project in maintenance mode, and its documented API as it
> exists today is the contract this threat model is measured against. In most
> cases you should choose a different library. For details and the maintainers'
> recommendations, see
> [Project Status](https://momentjs.com/docs/#/-project-status/).

## Elements Moment Does NOT Trust

1. **Data provided to Moment functions.** Moment treats the values passed to its
   parsing, formatting, and manipulation APIs (for example `moment(input)`,
   `.format(token)`, `.add`, `.diff`) as data. It parses leniently and does not
   validate the semantic correctness of inputs. _If an untrusted input can cause
   Moment to execute behavior beyond what is documented, such as an
   unrecoverable crash, unbounded resource consumption, pollution of globals, or
   code execution, that would indicate a security vulnerability._

2. **Untrusted network sources or user controlled data.** Any input derived from
   unvalidated user input, network responses, file contents, or deserialized
   data is untrusted. Moment does not perform input isolation or sandboxing.

3. **Tampering with Moment internals at runtime.** Modifying Moment's internal
   symbols, monkey patching its functions, or overwriting internal references at
   runtime is outside the trusted boundary. If such modification changes Moment
   behavior, that reflects a compromise of trusted code, not a Moment
   vulnerability.

## Elements Moment Trusts

1. **The JavaScript runtime and its standard library.** Moment assumes a
   correct, uncompromised runtime environment (Node.js, browser, or equivalent).
   Vulnerabilities in the runtime itself, and the language's own prototype chain
   semantics, are out of scope.

2. **The environment and its configuration.** Moment relies on the correct
   functioning of the host environment and the global objects it uses (`Object`,
   `Array`, `Date`, `Intl`, `JSON`).

3. **The code that invokes Moment.** The application or library using Moment is
   responsible for validating user input and deciding what data is safe to pass
   in, including not routing untrusted input into Moment's global state setters.

4. **Installed package integrity.** Moment assumes the installed package (via
   npm, a CDN, or similar) has not been tampered with and originates from the
   legitimate distribution channel.

5. **The privileges and permissions of the execution context.** Moment inherits
   the privileges of the user or process that invokes it. Over privileged
   execution environments are not within scope.

## Global state is a documented design property

Moment maintains process global state by design. The active locale, the registry
of defined locales, and the global default configuration are shared across the
whole process, and `moment.locale()`, `moment.defineLocale()`,
`moment.updateLocale()`, and the global configuration setters mutate that shared
state on purpose so that a single call changes formatting behavior everywhere.

Because that state is global and mutable by design, passing untrusted input into
one of these setters, or sharing a single global Moment across trust domains, is
an application decision. Corruption, exceptions, or altered formatting that can
only be reached when attacker controlled input flows into a global setter is out
of scope; the documented guidance is to validate locale names against an
allowlist before setting them. Genuine hardening gaps here (for example an
internal registry that should reject reserved keys, or a lookup that should use
own property checks) are still worth fixing as robustness improvements, and may
be tracked as public issues, but are not treated as security vulnerabilities.

## Examples of Vulnerabilities (in scope)

- **Inefficient Regular Expression Complexity
  ([CWE-1333](https://cwe.mitre.org/data/definitions/1333.html)).** A documented
  parsing or formatting path driven into super linear time by an input within
  its documented usage, so that a single reasonable input hangs the caller.

- **Path Traversal ([CWE-22](https://cwe.mitre.org/data/definitions/22.html)).**
  A crafted value passed to a documented API that causes Moment to resolve and
  load a file outside the intended locale directory, crossing from date handling
  into undocumented file system access.

- **Uncontrolled Resource Consumption
  ([CWE-400](https://cwe.mitre.org/data/definitions/400.html)).** Unbounded
  memory growth or non termination while operating on otherwise valid inputs
  within documented usage limits.

- **Unrecoverable Crash on Documented Usage
  ([CWE-248](https://cwe.mitre.org/data/definitions/248.html)).** Documented,
  trusted usage that throws in a way the caller cannot catch through the
  documented API, or that leaves Moment in a broken state the caller cannot
  recover from.

## Examples of Non-Vulnerabilities (out of scope)

### Unvalidated Application Input

Applications using Moment are responsible for input validation. Passing attacker
controlled data directly into Moment APIs, in particular into the global state
setters described above, is an application bug, not a Moment vulnerability.

Locale names and format strings are caller-validated identifiers, not free-form
data. The application is responsible for validating them (for example against an
allowlist of supported locales and a known set of format strings) before passing
them to Moment's resolution and formatting APIs or global state setters. Cost
from unvalidated identifiers, whether one oversized locale name or many distinct
locale names or format strings accumulating in Moment's process-global caches, is
an application responsibility, handled as robustness hardening rather than a
security vulnerability.

### Prototype Chain Reads in Internal Registries

Moment uses plain objects internally as registries and caches, for example for
defined locales and compiled format functions. Reading such a structure with an
attacker supplied key that collides with an inherited property (`__proto__`,
`constructor`, `prototype`) can resolve to a value from `Object.prototype`
rather than a real entry. This is only reachable when the application passes an
untrusted key into a Moment API, and the underlying read is JavaScript's own
prototype resolution, not behavior Moment introduces. Reading inherited
properties is how the language works, so a report that shows only read only
prototype access is describing JavaScript, not a Moment vulnerability. Reports
of this shape are treated as robustness gaps and addressed as ordinary hardening
(own property checks, null prototype registries, rejecting reserved keys).

### Type Confusion and Gadget Chains

Some Moment APIs identify or consume objects by shape, for example by checking
internal marker properties. A forged plain object that imitates that shape
(typically parsed from untrusted JSON) is an untrusted value that trusted code
chose to accept and forward, so the root cause is in the caller, not Moment.
More generally, a Moment vulnerability has to be exploitable through Moment
alone: if the impact depends on combining Moment behavior with a separate bug
elsewhere, or on another component later accepting an object shape Moment
produced, the root cause is in that other code.

### Lenient Parsing of Malformed Input

Moment's parser is intentionally lenient and falls back to best effort
interpretation of ambiguous or malformed input, emitting deprecation warnings in
some cases. Producing an unexpected but well formed date, or emitting a
documented warning, is documented behavior, not a vulnerability, unless it also
crashes, hangs, or corrupts state as described above.

### Malicious or Vulnerable Third-Party Packages ([CWE-1357](https://cwe.mitre.org/data/definitions/1357.html))

A malicious dependency that overrides Moment behavior or injects code into
Moment's namespace is not a Moment vulnerability. Moment trusts its runtime and
installation context.

### Environmental Misconfiguration ([CWE-15](https://cwe.mitre.org/data/definitions/15.html))

Issues arising from misconfigured execution environments, such as running
outdated Node.js versions or insecure browser configurations, are not Moment
vulnerabilities.

### Vulnerabilities Requiring an End-of-Life Runtime

Moment provides a stable API across many runtime versions. A vulnerability that
only manifests on an end of life JavaScript runtime, or that requires a bug in
the runtime itself, is out of scope.

### Supply Chain Compromise

Tampering with Moment packages in the npm registry or as served from a CDN,
machine in the middle attacks during installation or delivery, a compromised or
malicious CDN copy, or local file system manipulation are not vulnerabilities in
Moment itself. Applications loading Moment from a CDN are responsible for
pinning versions and using integrity checks such as Subresource Integrity.

### meteor/README.md

# Moment for Meteor

This package provides [Moment](https://momentjs.com/) for
[Meteor.js](https://www.meteor.com/).

It gets published to
[`momentjs:moment`](https://atmospherejs.com/momentjs/moment) on Atmosphere.