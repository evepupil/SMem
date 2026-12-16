### AGENTS.md

# AI Agents Instructions

Packages:

- `pkgs/core`: The core `date-fns` package.
- `pkgs/utc`: The `@date-fns/utc` package that provides the `UTCDate` class.
- `pkgs/tz`: The `@date-fns/tz` package that provides the `TZDate` class along with time zone utility functions.

## I18n

When working with locales, see the contributing instructions `core/docs/i18nContributionGuide.md`.

Often I18n PR authors forget to update the locale snapshots; do it by running `mise //pkgs/core:gen/locales/snapshots`.

## PRs

When working on a PR, use the `gh` CLI to switch to the branch: `gh pr checkout <pr_number>`.

If there are uncommitted changes, return to the human and ask for the next steps.

Often PRs are outdated and need to be rebased on the latest `main`. When explicitly requested, make sure `main` is up to date, switch to the PR branch, and then `git rebase main`. Don't push, and always mention that a rebase was done when reporting back to the human.

When the request task is done, report back to the human with a summary of what was done. Don't commit or push any changes unless explicitly requested.

## Git

Don't do any Git operations unless explicitly requested or this file instructs you to do so.

### CONTRIBUTING.md

# Contributing Guide

## Table of Contents

- [How to Help?](#how-to-help)

- [Contribution Guidelines](#contribution-guidelines)

- [Getting Started](#getting-started)

- [Testing](#testing)
  - [Unit tests](#unit-tests)
  - [REPL](#repl)
  - [Test build](#test-build)

- [Code Style Guide](#code-style-guide)
  - [Lint the Code](#lint-the-code)

- [Documentation](#documentation)
  - [JSDoc](#jsdoc)

## How to Help?

Help is always welcome. There are areas where you can help:

- The core functionality (performance improvements, bug fixes,
  new features, etc.).

- Documentation ([markdown documents](https://github.com/date-fns/date-fns/tree/master/docs),
  [TSDoc annotations in source code](https://github.com/date-fns/date-fns/blob/master/src/toDate/index.ts)).

- Test suite & development environment improvements.

- The [website](https://github.com/date-fns/date-fns.org).

If you see a gap, but don't have time, experience, or you just need help
with the library, don't hesitate to [start a discussion](https://github.com/date-fns/date-fns/discussions/new) or
[open a new issue](https://github.com/date-fns/date-fns/issues/new).

## Contribution Guidelines

Due to the modular nature of date-fns, it's more than open to new features.
However, when a new function duplicates the existing functionality, native API
or causes a significant build size increase, a PR might be rejected, or
the author can be asked to move the code to a new or another package.

Please follow the main contributing rules, to maintain date-fns' top quality:

- Follow style guides:
  - [Lint the code](#lint-the-code).

- Write tests.

- [Write documentation](#documentation).

- Don't update the changelog.

- Don't change the library version.

## Getting Started

1. Install [Node.js 22 or greater (LTS recommended)](https://nodejs.org/en/download/)

2. Fork the project, and clone your fork of the repo

3. Run `pnpm install` to install the dependencies

## Testing

### Unit tests

Node.js:

```sh
pnpm vitest run

# Or in the watch mode:
pnpm vitest watch
```

Browser

```sh
pnpm vitest run --browser

# Or in the watch mode:
pnpm vitest watch --browser
```

### REPL

To test functions in a REPL, use `tsx`:

```sh
pnpm tsx
```

...and then require individual functions:

```sh
> const toDate = require('./src/toDate').default
undefined
> toDate(1392098430000).toString()
'Tue Feb 11 2014 14:00:30 GMT+0800 (Singapore Standard Time)'
>
```

### Test build

To test the build, run:

```sh
./scripts/build/package.sh
cd lib
npm link

cd YOUR_PROJECT
npm link date-fns
```

[Read more about `npm link`](https://docs.npmjs.com/cli/commands/npm-link).

## Code Style Guide

### Lint the Code

The project follows [Prettier] code style and uses [ESLint] as the linter.
To lint the code, run:

```bash
pnpm run lint
```

[prettier]: https://prettier.io/
[eslint]: https://eslint.org/

## Documentation

### JSDoc

- [TSDoc](https://tsdoc.org/) is used for the code documentation.

- [TypeDoc](https://typedoc.org/) is used to parse the TSDoc annotations and populate the database.

### README.md

🔥️ **NEW**: [date-fns v4.0 with first-class time zone support is out!](https://blog.date-fns.org/v40-with-time-zone-support/)

<img alt="date-fns" title="date-fns" src="https://raw.githubusercontent.com/date-fns/date-fns/refs/heads/main/pkgs/core/docs/logotype.svg" width="150" />

date-fns provides the most comprehensive, yet simple and consistent toolset for manipulating JavaScript dates in a browser & Node.js

👉 [Documentation](https://date-fns.org/)

👉 [Blog](https://blog.date-fns.org/)

<hr>

It's like [Lodash](https://lodash.com) for dates

- It has [**200+ functions** for all occasions](https://date-fns.org/docs/Getting-Started/).
- **Modular**: Pick what you need. Works with webpack, Browserify, or Rollup and also supports tree-shaking.
- **Native dates**: Uses existing native type. It doesn't extend core objects for safety's sake.
- **Immutable & Pure**: Built using pure functions and always returns a new date instance.
- **TypeScript**: The library is 100% TypeScript with brand-new handcrafted types.
- **I18n**: Dozens of locales. Include only what you need.
- [and many more benefits](https://date-fns.org/)

---

Sponsored by:

<a href="https://coderabbit.link/datefns">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://www.coderabbit.ai/content/assets/white-typemark.svg">
    <img alt="CodeRabbit" src="https://www.coderabbit.ai/content/assets/orange-typemark.svg" width="170">
  </picture>
</a>

---

```js
import { compareAsc, format } from "date-fns";

format(new Date(2014, 1, 11), "yyyy-MM-dd");
//=> '2014-02-11'

const dates = [
  new Date(1995, 6, 2),
  new Date(1987, 1, 11),
  new Date(1989, 6, 10),
];
dates.sort(compareAsc);
//=> [
//   Wed Feb 11 1987 00:00:00,
//   Mon Jul 10 1989 00:00:00,
//   Sun Jul 02 1995 00:00:00
// ]
```

The library is available as an [npm package](https://www.npmjs.com/package/date-fns).
To install the package run:

```bash
npm install date-fns --save
```

## Docs

[See date-fns.org](https://date-fns.org/) for more details, API,
and other docs.

## License

[MIT © Sasha Koss](https://kossnocorp.mit-license.org/)

### SECURITY.md

# Security Policy

## Supported Versions

Security updates are applied only to the latest release.

## Reporting a Vulnerability

If you have discovered a security vulnerability in this project, please report it privately. **Do not disclose it as a public issue.**
This gives us time to work with you to fix the issue before public exposure, reducing the chance that the exploit will be used before a patch is released.
Please disclose it to [Sasha Koss](mailto:koss@nocorp.me). This project is maintained by a team of volunteers
on a reasonable-effort basis. As such, please give us at least 90 days to work on a fix before public exposure.

### pkgs/core/LICENSE.md

MIT License

Copyright (c) 2021 Sasha Koss and Lesha Koss https://kossnocorp.mit-license.org

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

### pkgs/core/docs/cdn.md

# CDN

The CDN versions of date-fns are available as the [`@date-fns/cdn`](https://www.jsdelivr.com/package/npm/@date-fns/cdn) package on jsDelivr and other CDNs. They expose the date-fns functionality via the `window.dateFns` global variable.

> ⚠️ The legacy CDN files in the `date-fns` package are deprecated and will be removed in a future version. They remain available for compatibility, but they log a migration notice in the console. Please update your URLs from `date-fns` to `@date-fns/cdn`.

Unlike the npm package, the CDN is transpiled to be compatible with IE11, so it supports a wide variety of legacy browsers and environments.

```html
<script src="https://cdn.jsdelivr.net/npm/@date-fns/cdn@4.4.0/cdn.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/@date-fns/cdn@4.4.0/locale/es/cdn.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/@date-fns/cdn@4.4.0/locale/ru/cdn.min.js"></script>
<script>
  dateFns.formatRelative(dateFns.subDays(new Date(), 3), new Date());
  //=> "last Friday at 7:26 p.m."

  dateFns.formatRelative(dateFns.subDays(new Date(), 3), new Date(), {
    locale: dateFns.locale.es,
  });
  //=> "el viernes pasado a las 19:26"

  dateFns.formatRelative(dateFns.subDays(new Date(), 3), new Date(), {
    locale: dateFns.locale.ru,
  });
  //=> "в прошлую пятницу в 19:26"
</script>
```

Legacy URLs still work for now but should be replaced:

```diff
- https://cdn.jsdelivr.net/npm/date-fns@VERSION/cdn.min.js
+ https://cdn.jsdelivr.net/npm/@date-fns/cdn@VERSION/cdn.min.js
```

The CDN versions are available for the main module, all & individual locales, and the FP submodule.

They come in two flavors: `cdn.js` and `cdn.min.js`. The latter is minified and should be used in production. The former is useful for debugging and development.

Keep in mind that using the CDN versions in production is suboptimal because they bundle all the date-fns functionality you will never use. It's much better to use the npm package and a tree-shaking-enabled bundler like webpack or Rollup. However, the CDN versions are helpful for quick prototyping, small projects, educational purposes, or working in a legacy environment.

## Main module

The main module with all functions bundled:

```
https://cdn.jsdelivr.net/npm/@date-fns/cdn@VERSION/cdn.js
https://cdn.jsdelivr.net/npm/@date-fns/cdn@VERSION/cdn.min.js
```

You can access it via the `dateFns` global variable:

```html
<script src="https://cdn.jsdelivr.net/npm/@date-fns/cdn@4.4.0/cdn.min.js"></script>
<script>
  dateFns.addDays(new Date(2014, 1, 11), 10);
  //=> Tue Feb 21 2014 00:00:00
</script>
```

## The FP submodule

The FP submodule with all functions bundled:

```
https://cdn.jsdelivr.net/npm/@date-fns/cdn@VERSION/fp/cdn.js
https://cdn.jsdelivr.net/npm/@date-fns/cdn@VERSION/fp/cdn.min.js
```

You can access it via the `dateFns.fp` global variable:

```html
<script src="https://cdn.jsdelivr.net/npm/@date-fns/cdn@4.4.0/fp/cdn.min.js"></script>
<script>
  dateFns.fp.addDays(10, new Date(2014, 1, 11));
  //=> Tue Feb 21 2014 00:00:00
</script>
```

## Locales

All locales bundled:

```
https://cdn.jsdelivr.net/npm/@date-fns/cdn@VERSION/locale/cdn.js
https://cdn.jsdelivr.net/npm/@date-fns/cdn@VERSION/locale/cdn.min.js
```

You can access them via the `dateFns.locale` global variable:

```html
<script src="https://cdn.jsdelivr.net/npm/@date-fns/cdn@4.4.0/cdn.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/@date-fns/cdn@4.4.0/locale/cdn.min.js"></script>
<script>
  dateFns.formatRelative(dateFns.subDays(new Date(), 3), new Date(), {
    locale: dateFns.locale.es,
  });
  //=> "el viernes pasado a las 19:26"
</script>
```

The locales are also available as individual files.

```
https://cdn.jsdelivr.net/npm/@date-fns/cdn@VERSION/locale/LOCALE/cdn.js
https://cdn.jsdelivr.net/npm/@date-fns/cdn@VERSION/locale/LOCALE/cdn.min.js
```

You can access them via the `dateFns.locale.LOCALE` global variable:

```html
<script src="https://cdn.jsdelivr.net/npm/@date-fns/cdn@4.4.0/cdn.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/@date-fns/cdn@4.4.0/locale/es/cdn.min.js"></script>
<script>
  dateFns.formatRelative(dateFns.subDays(new Date(), 3), new Date(), {
    locale: dateFns.locale.es,
  });
  //=> "el viernes pasado a las 19:26"
</script>
```

### pkgs/core/docs/fp.md

# FP Guide

**date-fns** v2.x provides [functional programming](https://en.wikipedia.org/wiki/Functional_programming) (FP)
friendly functions, like those in [lodash](https://github.com/lodash/lodash/wiki/FP-Guide),
that support [currying](https://en.wikipedia.org/wiki/Currying).

## Table of Contents

- [Usage](#usage)

- [Using Function Composition](#using-function-composition)

## Usage

FP functions are provided via `'date-fns/fp'` submodule.

Functions with options (`format`, `parse`, etc.) have two FP counterparts:
one that has the options object as its first argument and one that hasn't.
The name of the former has `WithOptions` added to the end of its name.

In **date-fns'** FP functions, the order of arguments is reversed.

```javascript
import { addYears, formatWithOptions } from "date-fns/fp";
import { eo } from "date-fns/locale";
import toUpper from "lodash/fp/toUpper"; // 'date-fns/fp' is compatible with 'lodash/fp'!

// If FP function has not received enough arguments, it returns another function
const addFiveYears = addYears(5);

// Several arguments can be curried at once
const dateToString = formatWithOptions({ locale: eo }, "d MMMM yyyy");

const dates = [
  new Date(2017, 0 /* Jan */, 1),
  new Date(2017, 1 /* Feb */, 11),
  new Date(2017, 6 /* Jul */, 2),
];

const formattedDates = dates.map(addFiveYears).map(dateToString).map(toUpper);
//=> ['1 JANUARO 2022', '11 FEBRUARO 2022', '2 JULIO 2022']
```

## Using Function Composition

The main advantage of FP functions is support of functional-style
[function composing](https://medium.com/making-internets/why-using-chain-is-a-mistake-9bc1f80d51ba).

In the example above, you can compose `addFiveYears`, `dateToString` and `toUpper` into a single function:

```javascript
const formattedDates = dates.map((date) =>
  toUpper(dateToString(addFiveYears(date))),
);
```

Or you can use `compose` function provided by [lodash](https://lodash.com) to do the same in more idiomatic way:

```javascript
import { compose } from "lodash/fp/compose";

const formattedDates = dates.map(compose(toUpper, dateToString, addFiveYears));
```

Or if you prefer natural direction of composing (as opposed to the computationally correct order),
you can use lodash' `flow` instead:

```javascript
import flow from "lodash/fp/flow";

const formattedDates = dates.map(flow(addFiveYears, dateToString, toUpper));
```

### pkgs/core/docs/gettingStarted.md

# Getting Started

## Table of Contents

- [Introduction](#introduction)

- [Submodules](#submodules)

- [Installation](#installation)

## Introduction

**date-fns** provides the most comprehensive, yet simple and consistent toolset
for manipulating **JavaScript dates** in **a browser** & **Node.js**.

**date-fns** is like [lodash](https://lodash.com) for dates. It has
[**200+ functions** for all occasions](https://date-fns.org/docs/).

```js
import { format, compareAsc } from "date-fns";

format(new Date(2014, 1, 11), "MM/dd/yyyy");
//=> '02/11/2014'

const dates = [
  new Date(1995, 6, 2),
  new Date(1987, 1, 11),
  new Date(1989, 6, 10),
];
dates.sort(compareAsc);
//=> [
//   Wed Feb 11 1987 00:00:00,
//   Mon Jul 10 1989 00:00:00,
//   Sun Jul 02 1995 00:00:00
// ]
```

## Submodules

**date-fns** includes some optional features as submodules in the npm package.
Here is the list of them, in order of nesting:

- FP — functional programming-friendly variations of the functions. See [FP Guide](https://date-fns.org/docs/FP-Guide);

The later submodules are also included inside the former if you want to use multiple features from the list.

To use submodule features, [install the npm package](#npm) and then import a function from a submodule:

```js
// The main submodule:
import { addDays } from "date-fns";

// FP variation:
import { addDays, format } from "date-fns/fp";
```

## Installation

The library is available as an [npm package](https://www.npmjs.com/package/date-fns).

To install the package, run:

```bash
npm install date-fns --save
# or
yarn add date-fns
```

Start using:

```js
import { formatDistance, subDays } from "date-fns";

formatDistance(subDays(new Date(), 3), new Date(), { addSuffix: true });
//=> "3 days ago"
```

### pkgs/core/docs/i18n.md

# Internationalization

## Table of Contents

- [Usage](#usage)

- [Adding New Language](#adding-new-language)

## Usage

There are just a few functions that support I18n:

- [`format`](https://date-fns.org/docs/format)
- [`formatDistance`](https://date-fns.org/docs/formatDistance)
- [`formatDistanceStrict`](https://date-fns.org/docs/formatDistanceStrict)
- [`formatRelative`](https://date-fns.org/docs/formatRelative)

To use a locale, you need to require it and then pass
as an option to a function:

```js
import { formatDistance } from "date-fns";
// Require Esperanto locale
import { eo } from "date-fns/locale";

const result = formatDistance(
  new Date(2016, 7, 1),
  new Date(2015, 0, 1),
  { locale: eo }, // Pass the locale as an option
);
//=> 'pli ol 1 jaro'
```

It might seem complicated to require and pass locales as options,
but unlike Moment.js which bloats your build with all the locales
by default date-fns forces developer to manually require locales when needed.
To make API simple, we encourage you to write tiny wrappers and use those
instead of original functions:

```js
// app/_lib/format.js

import { format } from "date-fns";
import { enGB, eo, ru } from "date-fns/locale";

const locales = { enGB, eo, ru };

// by providing a default string of 'PP' or any of its variants for `formatStr`
// it will format dates in whichever way is appropriate to the locale
export default function (date, formatStr = "PP") {
  return format(date, formatStr, {
    locale: locales[window.__localeId__], // or global.__localeId__
  });
}

// Later:

import format from "app/_lib/format";

window.__localeId__ = "enGB";
format(friday13, "EEEE d");
//=> 'Friday 13'

window.__localeId__ = "eo";
format(friday13, "EEEE d");
//=> 'vendredo 13'

// If the format string is omitted, it will take the default for the locale.
window.__localeId__ = "enGB";
format(friday13);
//=> Jul 13, 2019

window.__localeId__ = "eo";
format(friday13);
//=> 2019-jul-13
```

## Adding New Language

At the moment there is no definitive guide, so if you feel brave enough,
use this quick guide:

- First of all, [create an issue](https://github.com/date-fns/date-fns/issues/new?title=XXX%20language%20support)
  so you won't overlap with others.
- A detailed explanation of how to [add a new locale](https://github.com/date-fns/date-fns/blob/master/docs/i18nContributionGuide.md#adding-a-new-locale).
- Use [English locale](https://github.com/date-fns/date-fns/tree/master/src/locale/en-US)
  as the basis and then incrementally adjust the tests and the code.
- Directions on [adding a locale with the same language as another locale](https://github.com/date-fns/date-fns/blob/master/docs/i18nContributionGuide.md#creating-a-locale-with-the-same-language-as-another-locale).
- If you have questions or need guidance, leave a comment in the issue.

Thank you for your support!

### pkgs/core/docs/i18nContributionGuide.md

# I18n Contribution Guide

## Table of Contents

- [Adding a new locale](#adding-a-new-locale)
  - [Choosing a directory name for a locale](#choosing-a-directory-name-for-a-locale)

  - [index.js](#index.js)

  - [localize](#localize)
    - [localize.ordinalNumber](#localize.ordinalnumber)

    - [localize.era and using buildLocalizeFn function](#localize.era-and-using-buildlocalizefn-function)

    - [Formatting localizers](#formatting-localizers)

    - [localize.quarter](#localize.quarter)

    - [localize.month](#localize.month)

    - [localize.day](#localize.day)

    - [localize.dayPeriod](#localize.dayperiod)

  - [formatLong](#formatlong)
    - [formatLong.dateFormats](#formatlong.dateformats)

    - [formatLong.timeFormats](#formatlong.timeformats)

    - [formatLong.dateTimeFormats](#formatlong.datetimeformats)

  - [formatRelative](#formatrelative)

  - [match](#match)

  - [formatDistance](#formatdistance)

  - [Tests](#tests)

- [Creating a locale with the same language as another locale](#creating-a-locale-with-the-same-language-as-another-locale)

## Adding a new locale

To add a new locale:

- [Choose a directory name for it](#choosing-a-directory-name-for-a-locale).

- Copy the content of an existing locale (e.g. `en-US`) into the newly created directory.

- Replace the values in the content with yours file-by-file.
  Use [CLDR data](https://www.unicode.org/cldr/charts/32/summary/root.html)
  as a point of reference which values to choose.

All locales contain a number of properties:

- [`formatDistance`](#formatdistance) — distance localizer function used by `formatDistance` and `formatDistanceStrict`.
- [`formatLong`](#formatlong) — contains long date localizer functions used by `format` and `formatRelative`.
- [`formatRelative`](#formatrelative) — relative date localizer function used by `formatRelative`.
- [`localize`](#localize) — contains functions, which localize the various date values. Required by `format` and `formatRelative`.
- [`match`](#match) — contains functions to parse date values. Required by `parse`.
- [`options`](#indexjs) — contains the index of the first day of the week for functions such as `startOfWeek`,
  and the value which determines the first week of the year
  for functions like `setWeek`.

### Choosing a directory name for a locale

Use the four letter code for the directory name (e.g. `en-GB`),

Use the two/three letter code:

- if the language code and the country code are the same (e.g. `pt` instead of `pt-PT`).

- if the language is used in only one country (e.g. `fil` instead of `fil-PH`).

- if all countries who use the language
  also use the same regional standards: the first day of the week,
  the week numbering (see: https://en.wikipedia.org/wiki/Week#The_ISO_week_date_system),
  calendar date format (see: https://en.wikipedia.org/wiki/Calendar_date)
  and date representation (see: https://en.wikipedia.org/wiki/Date_and_time_representation_by_country
  and: https://en.wikipedia.org/wiki/Date_format_by_country)
  (e.g. `ca` instead of `ca-ES` and `ca-AD`).

### index.js

Locale's `index.js` is where all the properties of the locale are combined in a single file,
documented in JSDoc format.

```javascript
import formatDistance from "./_lib/formatDistance/index.js";
import formatLong from "./_lib/formatLong/index.js";
import formatRelative from "./_lib/formatRelative/index.js";
import localize from "./_lib/localize/index.js";
import match from "./_lib/match/index.js";

/**
 * @type {Locale}
 * @category Locales
 *
 * // Name of the locale.
 * // Inside the parentheses - name of the country - if the locale uses the four letter code, e.g. en-US, fr-CA or pt-BR.
 * @summary English locale (United States).
 *
 * // Name of the language (used by https://date-fns.org/ website)
 * @language English
 *
 * // ISO 639-2 code. See the list here:
 * // https://www.loc.gov/standards/iso639-2/php/code_list.php
 * // Used by https://date-fns.org/ to detect the list of the countries that uses the language.
 * @iso-639-2 eng
 *
 * // Authors of the locale (including anyone who corrected or fixed the locale)
 * @author Sasha Koss [@kossnocorp]{@link https://github.com/kossnocorp}
 * @author Lesha Koss [@leshakoss]{@link https://github.com/leshakoss}
 */
var locale = {
  code: "en",
  formatDistance: formatDistance,
  formatLong: formatLong,
  formatRelative: formatRelative,
  localize: localize,
  match: match,
  options: {
    // Index of the first day of the week.
    // Sunday is 0, Monday is 1, Saturday is 6.
    weekStartsOn: 0,

    // Nth of January which is always in the first week of the year. See:
    // https://en.wikipedia.org/wiki/Week#The_ISO_week_date_system
    // http://www.pjh2.de/datetime/weeknumber/wnd.php?l=en
    firstWeekContainsDate: 1,
  },
};

export default locale;
```

### localize

Put this object in `_lib/localize/index.js` inside your locale directory.
Contains a number of functions for used by `format`:

```js
var localize = {
  ordinalNumber,
  era,
  quarter,
  month,
  day,
  dayPeriod,
};

export default localize;
```

#### localize.ordinalNumber

Function that takes a numeric argument and returns a string with ordinal number:

```js
// In `en-US` locale:
function ordinalNumber(dirtyNumber, dirtyOptions) {
  var number = Number(dirtyNumber);

  var rem100 = number % 100;
  if (rem100 > 20 || rem100 < 10) {
    switch (rem100 % 10) {
      case 1:
        return number + "st";
      case 2:
        return number + "nd";
      case 3:
        return number + "rd";
    }
  }
  return number + "th";
}

var localize = {
  ordinalNumber: ordinalNumber,
  // ...
};
```

If the form of the ordinal number depends on the grammatical case (or other grammatical structures),
use `options.unit` argument which could be one of the values 'year', 'quarter', 'month', 'week',
'date', 'dayOfYear', 'day', 'hour', 'minute' or 'second':

```js
// In `ru` locale:
function ordinalNumber(dirtyNumber, dirtyOptions) {
  var options = dirtyOptions || {};
  var unit = String(options.unit);
  var suffix;

  if (unit === "date") {
    suffix = "-е";
  } else if (unit === "week" || unit === "minute" || unit === "second") {
    suffix = "-я";
  } else {
    suffix = "-й";
  }

  return dirtyNumber + suffix;
}
```

#### localize.era and using buildLocalizeFn function

Localizes a numeric era. Takes either 0 or 1 as the first argument.
As with many of the `localize` functions, they can be generated by built-in
`buildLocalizeFn` function.

From the CLDR chart, use ['Date & Time'/'Gregorian'/'Eras'](https://www.unicode.org/cldr/charts/32/summary/en.html#1771) values.

```js
// In `en-US` locale:
import buildLocalizeFn from "../../../_lib/buildLocalizeFn/index.js";

var eraValues = {
  narrow: ["B", "A"],
  abbreviated: ["BC", "AD"],
  wide: ["Before Christ", "Anno Domini"],
};

var localize = {
  // ...
  era: buildLocalizeFn({
    values: eraValues,
    defaultWidth: "wide",
  }),
  // ...
};

export default localize;
```

General usage of the function:

```js
var result = locale.localize.era(1, { width: "abbreviated" });
//=> 'AD'
```

If `width` is not provided or the `values` object does not contain values for the provided width,
`defaultWidth` will be used. `defaultWidth` should indicate the longest form of the localized value.
The same is true for all other `localize` functions.
`width` for `localize.era` function could be either 'narrow', 'abbreviated' or 'wide'.

```js
var result = locale.localize.era(1, { width: "foobar" });
//=> 'Anno Domini'
```

#### Formatting localizers

For some languages, there is a difference between "stand-alone" localizers and "formatting" localizers.
"Stand-alone" means that the resulting value should make grammatical sense without context.
"Formatting" means that the resulting value should be decided using the grammar rules of the language
as if the value was a part of a date.
For example, for languages with grammatical cases, the stand-alone month could be in the nominative case ("January"),
and the formatting month could decline as a part of the phrase "1st of January".
In this case, use parameters `formattingValues` and `defaultFormattingWidth` of `buildLocalizeFn` function.

Any localizer could be stand-alone and formatting.
Check the CLDR chart for the unit to see if stand-alone and formatting values are different for a certain unit.
If there's no difference (usually it happens in languages without grammatical cases),
parameters `formattingValues` and `defaultFormattingWidth` are not needed.

In this example, in Russian language a stand-alone month is in the nominative case ("январь"),
and formatting month is in the genitive case ("января" as in "1-е января"). Notice the different endings:

```js
// In `ru` locale:
var monthValues = {
  narrow: ["Я", "Ф", "М", "А", "М", "И", "И", "А", "С", "О", "Н", "Д"],
  abbreviated: [
    "янв.",
    "фев.",
    "март",
    "апр.",
    "май",
    "июнь",
    "июль",
    "авг.",
    "сент.",
    "окт.",
    "нояб.",
    "дек.",
  ],
  wide: [
    "январь",
    "февраль",
    "март",
    "апрель",
    "май",
    "июнь",
    "июль",
    "август",
    "сентябрь",
    "октябрь",
    "ноябрь",
    "декабрь",
  ],
};
var formattingMonthValues = {
  narrow: ["Я", "Ф", "М", "А", "М", "И", "И", "А", "С", "О", "Н", "Д"],
  abbreviated: [
    "янв.",
    "фев.",
    "мар.",
    "апр.",
    "мая",
    "июн.",
    "июл.",
    "авг.",
    "сент.",
    "окт.",
    "нояб.",
    "дек.",
  ],
  wide: [
    "января",
    "февраля",
    "марта",
    "апреля",
    "мая",
    "июня",
    "июля",
    "августа",
    "сентября",
    "октября",
    "ноября",
    "декабря",
  ],
};

var localize = {
  // ...
  month: buildLocalizeFn({
    values: monthValues,
    defaultWidth: "wide",
    formattingValues: formattingMonthValues,
    defaultFormattingWidth: "wide",
  }),
  // ...
};

export default localize;
```

#### localize.quarter

Localizes a quarter. Takes 1, 2, 3 or 4 as the first argument.
`width` could be either 'narrow', 'abbreviated' or 'wide'.
From the CLDR chart, use ['Date & Time'/'Gregorian'/'Quarters'](https://www.unicode.org/cldr/charts/32/summary/en.html#1781) values.

```js
// In `en-US` locale:
import buildLocalizeFn from "../../../_lib/buildLocalizeFn/index.js";

var quarterValues = {
  narrow: ["1", "2", "3", "4"],
  abbreviated: ["Q1", "Q2", "Q3", "Q4"],
  wide: ["1st quarter", "2nd quarter", "3rd quarter", "4th quarter"],
};

var localize = {
  // ...
  quarter: buildLocalizeFn({
    values: quarterValues,
    defaultWidth: "wide",
    argumentCallback: function (quarter) {
      return Number(quarter) - 1;
    },
  }),
  // ...
};

export default localize;
```

Note the usage of `argumentCallback` here. It converts the value passed into `localize.quarter` function
(one of 1, 2, 3 or 4) into the index of the values array inside `quarterValues` (one of 0, 1, 2 or 3).

#### localize.month

Localizes a month. Takes numbers between 0 (for January) and 11 (for December).
`width` could be either 'narrow', 'abbreviated' or 'wide'.
From the CLDR chart, use ['Date & Time'/'Gregorian'/'Months'](https://www.unicode.org/cldr/charts/32/summary/en.html#1793) values.

```js
// In `en-US` locale:
import buildLocalizeFn from "../../../_lib/buildLocalizeFn/index.js";

var monthValues = {
  narrow: ["J", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"],
  abbreviated: [
    "Jan",
    "Feb",
    "Mar",
    "Apr",
    "May",
    "Jun",
    "Jul",
    "Aug",
    "Sep",
    "Oct",
    "Nov",
    "Dec",
  ],
  wide: [
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
  ],
};

var localize = {
  // ...
  month: buildLocalizeFn({
    values: monthValues,
    defaultWidth: "wide",
  }),
  // ...
};

export default localize;
```

**NOTE**: in English, the names of days of the week and months are capitalized.
Check if the same is true for the language you're working on.
Generally, formatted dates should look like they are in the middle of a sentence,
e.g. in Spanish language the weekdays and months should be in the lowercase:

```js
// In `es` locale:
var monthValues = {
  narrow: ["E", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"],
  abbreviated: [
    "ene.",
    "feb.",
    "mar.",
    "abr.",
    "may.",
    "jun.",
    "jul.",
    "ago.",
    "sep.",
    "oct.",
    "nov.",
    "dic.",
  ],
  wide: [
    "enero",
    "febrero",
    "marzo",
    "abril",
    "mayo",
    "junio",
    "julio",
    "agosto",
    "septiembre",
    "octubre",
    "noviembre",
    "diciembre",
  ],
};
```

`monthValues.narrow` are usually capitalized in every language. Check the CLDR chart for your language.

#### localize.day

Localizes a week day. Takes numbers between 0 (for Sunday) and 6 (for Saturday).
`width` could be either 'narrow', 'short', 'abbreviated' or 'wide'.
From the CLDR chart, use ['Date & Time'/'Gregorian'/'Days'](https://www.unicode.org/cldr/charts/32/summary/en.html#1829) values.

```js
// In `en-US` locale:
import buildLocalizeFn from "../../../_lib/buildLocalizeFn/index.js";

var dayValues = {
  narrow: ["S", "M", "T", "W", "T", "F", "S"],
  short: ["Su", "Mo", "Tu", "We", "Th", "Fr", "Sa"],
  abbreviated: ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"],
  wide: [
    "Sunday",
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
  ],
};

var localize = {
  // ...
  day: buildLocalizeFn({
    values: dayValues,
    defaultWidth: "wide",
  }),
  // ...
};

export default localize;
```

**NOTE**: the rules of capitalization from `localize.month` are also true for `localize.day`.

#### localize.dayPeriod

Localizes a certain day period.
Could take one of these strings as the argument: 'am', 'pm', 'midnight', 'noon', 'morning', 'afternoon', 'evening', 'night'.
`width` could be either 'narrow', 'abbreviated' or 'wide'.
From the CLDR chart, use ['Date & Time'/'Gregorian'/'Day periods'](https://www.unicode.org/cldr/charts/32/summary/en.html#1857) values.

```js
// In `en-US` locale:
import buildLocalizeFn from "../../../_lib/buildLocalizeFn/index.js";

var dayPeriodValues = {
  narrow: {
    am: "a",
    pm: "p",
    midnight: "mi",
    noon: "n",
    morning: "in the morning",
    afternoon: "in the afternoon",
    evening: "in the evening",
    night: "at night",
  },
  abbreviated: {
    am: "AM",
    pm: "PM",
    midnight: "midnight",
    noon: "noon",
    morning: "in the morning",
    afternoon: "in the afternoon",
    evening: "in the evening",
    night: "at night",
  },
  wide: {
    am: "a.m.",
    pm: "p.m.",
    midnight: "midnight",
    noon: "noon",
    morning: "in the morning",
    afternoon: "in the afternoon",
    evening: "in the evening",
    night: "at night",
  },
};

var localize = {
  // ...
  dayPeriod: buildLocalizeFn({
    values: dayPeriodValues,
    defaultWidth: "wide",
  }),
};

export default localize;
```

### formatLong

Put this object in `_lib/formatLong/index.js` inside your locale directory.
Locale date formats written in `format` token string format.
See the list of tokens: https://date-fns.org/docs/format
Use https://en.wikipedia.org/wiki/Date_format_by_country and CLDR chart as the reference.

#### formatLong.dateFormats

Use ['Date & Time'/'Gregorian'/'Formats - Standard - Date Formats'](https://www.unicode.org/cldr/charts/32/summary/en.html#1901) values
from the CLDR chart as a reference.

```js
// In `en-US` locale
import buildFormatLongFn from "../../../_lib/buildFormatLongFn/index.js";

var dateFormats = {
  full: "EEEE, MMMM do, y",
  long: "MMMM do, y",
  medium: "MMM d, y",
  short: "MM/dd/yyyy",
};

var formatLong = {
  date: buildFormatLongFn({
    formats: dateFormats,
    defaultWidth: "full",
  }),
  // ...
};

export default formatLong;
```

`dateFormats.long` usually contains the longest form of writing the year, the month, and the day of the month.
Use ordinal day of the month ('do' token) where applicable (date-fns, unlike CLDR supports ordinal numbers).

`dateFormats.full` contains the same but with the day of the week.

`dateFormats.medium` contains the same values as `dateFormats.long`, but with short form of month and non-ordinal day.

`dateFormats.short` usually contains a strictly numerical form of the date.
Pay attention to the order of units (big-, little- or middle-endian)

#### formatLong.timeFormats

Use ['Date & Time'/'Gregorian'/'Formats - Standard - Time Formats'](https://www.unicode.org/cldr/charts/32/summary/en.html#1906) values
from the CLDR chart as a reference.

Use some variation of 'h:mm aa' for 12-hour clock locales or 'H:mm' for 24-hour clock locales. Use the local time separator.

```js
// In `en-US` locale
import buildFormatLongFn from "../../../_lib/buildFormatLongFn/index.js";

var timeFormats = {
  full: "h:mm:ss a zzzz",
  long: "h:mm:ss a z",
  medium: "h:mm:ss a",
  short: "h:mm a",
};

var formatLong = {
  // ...
  time: buildFormatLongFn({
    formats: timeFormats,
    defaultWidth: "full",
  }),
  // ...
};

export default formatLong;
```

#### formatLong.dateTimeFormats

Use
['Date & Time'/'Gregorian'/'Formats - Standard - Date & Time Combination Formats'](https://www.unicode.org/cldr/charts/32/summary/en.html#1910)
values from the CLDR chart.

```js
// In `en-US` locale
import buildFormatLongFn from "../../../_lib/buildFormatLongFn/index.js";

var dateTimeFormats = {
  full: "{{date}} 'at' {{time}}",
  long: "{{date}} 'at' {{time}}",
  medium: "{{date}}, {{time}}",
  short: "{{date}}, {{time}}",
};

var formatLong = {
  // ...
  dateTime: buildFormatLongFn({
    formats: dateTimeFormats,
    defaultWidth: "full",
  }),
};

export default formatLong;
```

'{{date}}' and '{{time}}' from the strings will be replaced with the date and time respectively.

### formatRelative

Put this function in `_lib/formatRelative/index.js` inside your locale directory.
Relative date formats written in `format` token string format.
See the list of tokens: https://date-fns.org/docs/format.
Has to process `lastWeek`, `yesterday`, `today`, `tomorrow`, `nextWeek` and `other` tokens.

```javascript
// In `en-US` locale
var formatRelativeLocale = {
  lastWeek: "'last' eeee 'at' p",
  yesterday: "'yesterday at' p",
  today: "'today at' p",
  tomorrow: "'tomorrow at' p",
  nextWeek: "eeee 'at' p",
  other: "P",
};

export default function formatRelative(token, date, baseDate, options) {
  return formatRelativeLocale[token];
}
```

You can use `date` and `baseDate` supplied to the function for the difficult situations
(e.g. grammatical genders and cases of the days of the week).
Example is below. Note the different grammatical case for weekdays (accusative instead of nominative)
and declension of word "прошлый" which depends on the grammatical gender of the weekday:

```javascript
// In `ru` locale
var accusativeWeekdays = [
  "воскресенье",
  "понедельник",
  "вторник",
  "среду",
  "четверг",
  "пятницу",
  "субботу",
];

function lastWeek(day) {
  var weekday = accusativeWeekdays[day];

  switch (day) {
    case 0:
      return "'в прошлое " + weekday + " в' p";
    case 1:
    case 2:
    case 4:
      return "'в прошлый " + weekday + " в' p";
    case 3:
    case 5:
    case 6:
      return "'в прошлую " + weekday + " в' p";
  }
}

function thisWeek(day) {
  // ...
}

function nextWeek(day) {
  // ...
}

var formatRelativeLocale = {
  lastWeek: function (date, baseDate, options) {
    var day = date.getDay();
    if (isSameUTCWeek(date, baseDate, options)) {
      return thisWeek(day);
    } else {
      return lastWeek(day);
    }
  },
  yesterday: "'вчера в' p",
  today: "'сегодня в' p",
  tomorrow: "'завтра в' p",
  nextWeek: function (date, baseDate, options) {
    var day = date.getDay();
    if (isSameUTCWeek(date, baseDate, options)) {
      return thisWeek(day);
    } else {
      return nextWeek(day);
    }
  },
  other: "P",
};

export default function formatRelative(token, date, baseDate, options) {
  var format = formatRelativeLocale[token];

  if (typeof format === "function") {
    return format(date, baseDate, options);
  }

  return format;
}
```

### match

Put this object in `_lib/match/index.js` inside your locale directory.
Contains the functions used by `parse` to parse a localized value:

```js
// In `en-US` locale:
import buildMatchPatternFn from "../../../_lib/buildMatchPatternFn/index.js";
import buildMatchFn from "../../../_lib/buildMatchFn/index.js";

var matchOrdinalNumberPattern = /^(\d+)(th|st|nd|rd)?/i;
var parseOrdinalNumberPattern = /\d+/i;

var matchEraPatterns = {
  narrow: /^(b|a)/i,
  abbreviated: /^(b\.?\s?c\.?|b\.?\s?c\.?\s?e\.?|a\.?\s?d\.?|c\.?\s?e\.?)/i,
  wide: /^(before christ|before common era|anno domini|common era)/i,
};
var parseEraPatterns = {
  any: [/^b/i, /^(a|c)/i],
};

var matchQuarterPatterns = {
  narrow: /^[1234]/i,
  abbreviated: /^q[1234]/i,
  wide: /^[1234](th|st|nd|rd)? quarter/i,
};
var parseQuarterPatterns = {
  any: [/1/i, /2/i, /3/i, /4/i],
};

var matchMonthPatterns = {
  narrow: /^[jfmasond]/i,
  abbreviated: /^(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)/i,
  wide: /^(january|february|march|april|may|june|july|august|september|october|november|december)/i,
};
var parseMonthPatterns = {
  narrow: [
    /^j/i,
    /^f/i,
    /^m/i,
    /^a/i,
    /^m/i,
    /^j/i,
    /^j/i,
    /^a/i,
    /^s/i,
    /^o/i,
    /^n/i,
    /^d/i,
  ],
  any: [
    /^ja/i,
    /^f/i,
    /^mar/i,
    /^ap/i,
    /^may/i,
    /^jun/i,
    /^jul/i,
    /^au/i,
    /^s/i,
    /^o/i,
    /^n/i,
    /^d/i,
  ],
};

var matchDayPatterns = {
  narrow: /^[smtwf]/i,
  short: /^(su|mo|tu|we|th|fr|sa)/i,
  abbreviated: /^(sun|mon|tue|wed|thu|fri|sat)/i,
  wide: /^(sunday|monday|tuesday|wednesday|thursday|friday|saturday)/i,
};
var parseDayPatterns = {
  narrow: [/^s/i, /^m/i, /^t/i, /^w/i, /^t/i, /^f/i, /^s/i],
  any: [/^su/i, /^m/i, /^tu/i, /^w/i, /^th/i, /^f/i, /^sa/i],
};

var matchDayPeriodPatterns = {
  narrow: /^(a|p|mi|n|(in the|at) (morning|afternoon|evening|night))/i,
  any: /^([ap]\.?\s?m\.?|midnight|noon|(in the|at) (morning|afternoon|evening|night))/i,
};
var parseDayPeriodPatterns = {
  any: {
    am: /^a/i,
    pm: /^p/i,
    midnight: /^mi/i,
    noon: /^no/i,
    morning: /morning/i,
    afternoon: /afternoon/i,
    evening: /evening/i,
    night: /night/i,
  },
};

var match = {
  ordinalNumber: buildMatchPatternFn({
    matchPattern: matchOrdinalNumberPattern,
    parsePattern: parseOrdinalNumberPattern,
    valueCallback: function (value) {
      return parseInt(value, 10);
    },
  }),

  era: buildMatchFn({
    matchPatterns: matchEraPatterns,
    defaultMatchWidth: "wide",
    parsePatterns: parseEraPatterns,
    defaultParseWidth: "any",
  }),

  quarter: buildMatchFn({
    matchPatterns: matchQuarterPatterns,
    defaultMatchWidth: "wide",
    parsePatterns: parseQuarterPatterns,
    defaultParseWidth: "any",
    valueCallback: function (index) {
      return index + 1;
    },
  }),

  month: buildMatchFn({
    matchPatterns: matchMonthPatterns,
    defaultMatchWidth: "wide",
    parsePatterns: parseMonthPatterns,
    defaultParseWidth: "any",
  }),

  day: buildMatchFn({
    matchPatterns: matchDayPatterns,
    defaultMatchWidth: "wide",
    parsePatterns: parseDayPatterns,
    defaultParseWidth: "any",
  }),

  dayPeriod: buildMatchFn({
    matchPatterns: matchDayPeriodPatterns,
    defaultMatchWidth: "any",
    parsePatterns: parseDayPeriodPatterns,
    defaultParseWidth: "any",
  }),
};

export default match;
```

These functions mirror those in `localize`.

For `matchPatterns` the patterns should match the whole meaningful word for the parsed value
(which will be cut from the string in the process of parsing).
`parsePatterns` contains patterns to detect one of the values from the result of `matchPatterns`
Note that the patterns for `parsePatterns` don't necessary contain the whole word:

```javascript
// In `en-US` locale:
var parseDayPatterns = {
  narrow: [/^s/i, /^m/i, /^t/i, /^w/i, /^t/i, /^f/i, /^s/i],
  any: [/^su/i, /^m/i, /^tu/i, /^w/i, /^th/i, /^f/i, /^sa/i],
};
```

but only the bare minimum to parse the value.

Also note that all patterns have "case-insensitive" flags
to match as much arbitrary user input as possible. For the same reason, try to match
any variation of diacritical marks:

```javascript
// In `eo` locale:
var matchDayPatterns = {
  narrow: /^[dlmĵjvs]/i,
  short: /^(di|lu|ma|me|(ĵ|jx|jh|j)a|ve|sa)/i,
  abbreviated: /^(dim|lun|mar|mer|(ĵ|jx|jh|j)a(ŭ|ux|uh|u)|ven|sab)/i,
  wide: /^(diman(ĉ|cx|ch|c)o|lundo|mardo|merkredo|(ĵ|jx|jh|j)a(ŭ|ux|uh|u)do|vendredo|sabato)/i,
};
var parseDayPatterns = {
  narrow: [/^d/i, /^l/i, /^m/i, /^m/i, /^(j|ĵ)/i, /^v/i, /^s/i],
  any: [/^d/i, /^l/i, /^ma/i, /^me/i, /^(j|ĵ)/i, /^v/i, /^s/i],
};
```

Here, for the word "dimanĉo" the functions will match also "dimancxo", "dimancho"
and even grammatically incorrect "dimanco".

Try to match any possible way of writing the word. Don't forget the grammatical cases:

```javascript
// In `ru` locale:
var matchMonthPatterns = {
  narrow: /^[яфмаисонд]/i,
  abbreviated:
    /^(янв|фев|март?|апр|ма[йя]|июн[ья]?|июл[ья]?|авг|сент?|окт|нояб?|дек)/i,
  wide: /^(январ[ья]|феврал[ья]|марта?|апрел[ья]|ма[йя]|июн[ья]|июл[ья]|августа?|сентябр[ья]|октябр[ья]|октябр[ья]|ноябр[ья]|декабр[ья])/i,
};
```

and variations of short weekdays and months:

```javascript
// In `ru` locale:
var matchDayPatterns = {
  narrow: /^[впсч]/i,
  short: /^(вс|во|пн|по|вт|ср|чт|че|пт|пя|сб|су)\.?/i,
  abbreviated: /^(вск|вос|пнд|пон|втр|вто|срд|сре|чтв|чет|птн|пят|суб).?/i,
  wide: /^(воскресень[ея]|понедельника?|вторника?|сред[аы]|четверга?|пятниц[аы]|суббот[аы])/i,
};
```

(here, the `abbreviated` pattern will match both `вск` and `вос` as the short of `воскресенье` {Sunday})

In `match.ordinalNumber` match ordinal numbers as well as non-ordinal numbers:

```javascript
// In `en-US` locale:
var matchOrdinalNumberPattern = /^(\d+)(th|st|nd|rd)?/i;
```

Don't forget the grammatical genders:

```javascript
// In `ru` locale:
var matchOrdinalNumberPattern = /^(\d+)(-?(е|я|й|ое|ье|ая|ья|ый|ой|ий|ый))?/i;
```

### formatDistance

`formatDistance` property of locale is a function which takes three arguments:
token passed by date-fns' `formatDistance` function (e.g. 'lessThanXMinutes'),
a number of units to be displayed by the function
(e.g. `locale.formatDistance('lessThanXMinutes', 5)` would display localized 'less than 5 minutes')
and object with options.

Your best guess is to copy `formatDistance` property from another locale and change the values.

### Tests

To test locales we use snapshots. See [`en-US` snapshot](https://github.com/date-fns/date-fns/blob/master/src/locale/en-US/snapshot.md) for an example.

To generate snapshots, run `pnpm run locale-snapshots`. The snapshot for the locale
you're working on will appear in the root locale directory (e.g. `src/locales/ru/snapshot.md`).

Once you are done with the locale, generate the snapshot and review the output values.

## Creating a locale with the same language as another locale

Import the locale properties already implemented for the language,
but replace unique properties.

```javascript
// Same as en-US
import formatDistance from "../en-US/_lib/formatDistance/index.js";
import formatRelative from "../en-US/_lib/formatRelative/index.js";
import localize from "../en-US/_lib/localize/index.js";
import match from "../en-US/_lib/match/index.js";

// Unique for en-GB
import formatLong from "./_lib/formatLong/index.js";

/**
 * @type {Locale}
 * @category Locales
 * @summary English locale (United Kingdom).
 * @language English
 * @iso-639-2 eng
 * @author John Doe [@example]{@link https://github.com/example}
 */
var locale = {
  formatDistance: formatDistance,
  formatLong: formatLong,
  formatRelative: formatRelative,
  localize: localize,
  match: match,

  // Unique for en-GB
  options: {
    weekStartsOn: 1,
    firstWeekContainsDate: 4,
  },
};

export default locale;
```

### pkgs/core/docs/release.md

# Releasing date-fns

1. First, make sure that the library is built by running `./scripts/build/build.sh` and committing and pushing any change you would have.

2. Then add the changelog entry generated by `node scripts/release/buildChangelog.ts` to (CHANGELOG.md)[../CHANGELOG.md]. Make sure that the output is valid Markdown and fix if there're any errors. Commit and push the file.

3. Using the version that the changelog script generated, run the command:

   ```bash
   env VERSION="vX.XX.X" APP_ENV="production" GOOGLE_APPLICATION_CREDENTIALS="secrets/production/key.json" ./scripts/release/release.sh
   ```

   The script will change `package.json`. **Do not commit the change, and reset it instead**.

4. Now when the package is published, go to [GitHub Releases](https://github.com/date-fns/date-fns/releases) and draft a new version using the changelog entry you generated earlier.

5. Finally, write an announce tweet using the created GitHub release as the tweet link.

You're done, great job!

### pkgs/core/docs/timeZones.md

# Time zones

Starting from v4, date-fns has first-class support for time zones. It is provided via [`@date-fns/tz`] and [`@date-fns/utc`] packages. Visit the links to learn more about corresponding packages.

Just like with everything else in date-fns, the time zones support has a minimal bundle size footprint with `UTCDateMini` and `TZDateMini` being `239 B` and `761 B`, respectively.

If you're looking for time zone support prior to date-fns v4, see the third-party [`date-fns-tz`](https://github.com/marnusw/date-fns-tz) package.

[See the announcement blog post](https://blog.date-fns.org/v40-with-time-zone-support/) for details about the motivation and implementation and [the change log entry for the list of changes in v4.0](https://date-fns.org/v4.0.0/docs/Change-Log#v4.0.0-2024-09-16).

## Working with time zones

There are two ways to start working with time zones:

- [Using the `Date` extensions `TZDate` and `UTCDate`](#using-tzdate-utcdate)
- [Using the date-fns functions' `in` option](#using-in-option)

### Using `TZDate` & `UTCDate`

One way is to use [`TZDate`](https://github.com/date-fns/tz) or [`UTCDate`](https://github.com/date-fns/tz) `Date` extensions,with regular date-fns functions:

```ts
import { TZDate } from "@date-fns/tz";
import { addHours } from "date-fns";

// Given that the system time zone is America/Los_Angeles
// where DST happens on Sunday, 13 March 2022, 02:00:00

// Using the system time zone will produce 03:00 instead of 02:00 because of DST:
const date = new Date(2022, 2, 13);
addHours(date, 2).toString();
//=> 'Sun Mar 13 2022 03:00:00 GMT-0700 (Pacific Daylight Time)'

// Using Asia/Singapore will provide the expected 02:00:
const tzDate = new TZDate(2022, 2, 13, "Asia/Singapore");
addHours(tzDate, 2).toString();
//=> 'Sun Mar 13 2022 02:00:00 GMT+0800 (Singapore Standard Time)'
```

You can safely mix and match regular `Date` instances, as well as `UTCDate` or `TZDate` in different time zones and primitive values (timestamps and strings). date-fns will normalize the arguments, taking the first object argument (`Date` or a `Date` extension instance) as the reference and return the result in the reference type:

```ts
import { TZDate } from "@date-fns/tz";
import { differenceInBusinessDays } from "date-fns";

const laterDate = new TZDate(2025, 0, 1, "Asia/Singapore");
const earlierDate = new TZDate(2024, 0, 1, "America/New_York");

// Will calculate in Asia/Singapore
differenceInBusinessDays(laterDate, earlierDate);
//=> 262

// Will calculate in America/New_York
differenceInBusinessDays(earlierDate, laterDate);
//=> -261
```

In the given example, the one-day difference comes from the fact that in New York (UTC-5), the `earlierDate` will be `Dec 31` rather than `Jan 1`:

```ts
laterDate.withTimeZone("Asia/Singapore").toString();
//=> 'Wed Jan 01 2025 00:00:00 GMT+0800 (Singapore Standard Time)'
earlierDate.withTimeZone("Asia/Singapore").toString();
//=> 'Mon Jan 01 2024 13:00:00 GMT+0800 (Singapore Standard Time)'

laterDate.withTimeZone("America/New_York").toString();
//=> 'Tue Dec 31 2024 11:00:00 GMT-0500 (Eastern Standard Time)'
earlierDate.withTimeZone("America/New_York").toString();
//=> 'Mon Jan 01 2024 00:00:00 GMT-0500 (Eastern Standard Time)'
```

This is essential to understand and consider when making calculations.

### Using `in` option

When it is important to get the value in a specific time zone or when you are unsure about the type of arguments, use the function context `in` option.

Each function, where the calculation might be affected by the time zone, like with `differenceInBusinessDays`, accepts the `in` option that provides the context for the arguments and the result, so you can explicitly say what time zone to use:

```ts
import { tz } from "@date-fns/tz";

// Will calculate in Asia/Singapore
differenceInBusinessDays(laterDate, earlierDate);
//=> 262

// Will normalize to America/Los_Angeles
differenceInBusinessDays(laterDate, earlierDate, {
  in: tz("America/Los_Angeles"),
});
//=> 261
```

In the example, we forced `differenceInBusinessDays` to use the Los Angeles time zone.

## Transposing date values

Sometimes, you want to transpose date values from a date instance to another time zone or vice versa. For that, you would use the `transpose` function:

```ts
import { transpose } from "date-fns";
import { tz } from "@date-fns/tz";

// Singapore is the system time zone:
const sgDate = new Date(2024, 8 /* Sep */, 7, 6, 5, 4);
//=> 'Wed Sep 07 2024 06:05:04 GMT+0800 (Singapore Standard Time)'

// Transpose the date to Los Angeles time zone:
const laDate = transpose(sgDate, tz("America/Los_Angeles"));
//=> 'Wed Sep 07 2024 06:05:04 GMT-0700 (Pacific Daylight Time)'

// Transpose back to local time zone using Date:
const systemDate = transpose(laDate, Date);
//=> 'Wed Sep 07 2024 06:05:04 GMT+0800 (Singapore Standard Time)'
```

This is the `date-fns-tz`'s `fromZonedTime` and `toZonedTime` equivalent.

## Further reading

Read more about the time zone packages visiting their READMEs:

- [`@date-fns/tz`]
- [`@date-fns/utc`]

[`@date-fns/tz`]: https://github.com/date-fns/tz
[`@date-fns/utc`]: https://github.com/date-fns/utc

### pkgs/core/docs/unicodeTokens.md

# Unicode Tokens

Starting with v2, `format` and `parse` use [Unicode tokens].

The tokens are different from Moment.js and other libraries that opted to use
custom formatting rules. While usage of a standard ensures compatibility and
the future of the library, it causes confusion that this document intends
to resolve.

## Popular mistakes

There are 4 tokens that cause most of the confusion:

- `D` and `DD` that represent the day of a year (1, 2, ..., 365, 366)
  are often confused with `d` and `dd` that represent the day of a month
  (1, 2, ..., 31).

- `YY` and `YYYY` that represent the local week-numbering year (44, 01, 00, 17)
  are often confused with `yy` and `yyyy` that represent the calendar year.

```js
// ❌ Wrong!
format(new Date(), "YYYY-MM-DD");
//=> 2018-10-283

// ✅ Correct
format(new Date(), "yyyy-MM-dd");
//=> 2018-10-10

// ❌ Wrong!
parse("11.02.87", "D.MM.YY", new Date()).toString();
//=> 'Sat Jan 11 1986 00:00:00 GMT+0200 (EET)'

// ✅ Correct
parse("11.02.87", "d.MM.yy", new Date()).toString();
//=> 'Wed Feb 11 1987 00:00:00 GMT+0200 (EET)'
```

To help with the issue, `format` and `parse` functions won't accept
these tokens without `useAdditionalDayOfYearTokens` option for `D` and `DD` and
`useAdditionalWeekYearTokens` options for `YY` and `YYYY`:

```js
format(new Date(), "D", { useAdditionalDayOfYearTokens: true });
//=> '283'

parse("365+1987", "DD+YYYY", new Date(), {
  useAdditionalDayOfYearTokens: true,
  useAdditionalWeekYearTokens: true,
}).toString();
//=> 'Wed Dec 31 1986 00:00:00 GMT+0200 (EET)'
```

[Unicode tokens]: https://www.unicode.org/reports/tr35/tr35-dates.html#Date_Field_Symbol_Table

### pkgs/core/docs/webpack.md

# webpack

## Removing unused languages from dynamic import

If a locale is imported dynamically, then all locales from date-fns are loaded by webpack into a bundle (~160kb) or split across the chunks. This prolongs the build process and increases the amount of space taken. However, it is possible to use webpack to trim down languages using [ContextReplacementPlugin].

Let's assume that we have a single point in which supported locales are present:

`config.js`:

```js
// `see date-fns/src/locale` for available locales
export const supportedLocales = ["en-US", "de", "pl", "it"];
```

We could also have a function that formats the date:

```js
const getLocale = (locale) => import(`date-fns-locale/locale/${locale}.js`); // or require() if using CommonJS

const formatDate = (date, formatStyle, locale) => {
  return format(date, formatStyle, {
    locale: getLocale(locale).default,
  });
};
```

In order to exclude unused languages we can use webpacks [ContextReplacementPlugin].

`webpack.config.js`:

```js
import webpack from "webpack";
import { supportedLocales } from "./config.js";

export default (config = {
  resolve: {
    alias: {
      "date-fns-locale": path.dirname(require.resolve("date-fns/package.json")),
    },
  },
  plugins: [
    new webpack.ContextReplacementPlugin(
      /date-fns[/\\]locale/,
      new RegExp(`(${locales.join("|")})\.js$`),
    ),
  ],
});
```

This results in a language bundle of ~23kb .

[contextreplacementplugin]: https://webpack.js.org/plugins/context-replacement-plugin/

### pkgs/core/examples/cdn/README.md

# Usage With CDN

See [basic.js](./basic.js), [fp.js](./fp.js), [locale.js](./locale.js) and [locales.js](./locales.js) for source code examples.

See [package.json scripts](./package.json) for CLI usage

### pkgs/core/examples/lodash-fp/README.md

# Usage With lodash FP

See [example.js](./example.js) for source code example.

See [package.json scripts](./package.json) for CLI usage.

## Build Example

```sh
npm install
npm run build
```

See ./dist for output.

## Minimal Build Size

You can see the build size:

```sh
gzip-size dist/example.min.js | pretty-bytes
#=> 23.4 kB
```

### pkgs/core/examples/node-esm/README.md

# Usage With Node.js ESM

See [example.js](./example.js), [fp.js](./fp.js) and [misc.js](./misc.js) for source code examples.

See [package.json scripts](./package.json) for CLI usage

### pkgs/core/examples/rollup/README.md

# Usage With Rollup

See [example.js](./example.js), [fp.js](./fp.js) and [misc.js](./misc.js) for source code examples.

See [package.json scripts](./package.json) for CLI usage.

## Build Example

```sh
npm install
npm run build
```

See ./dist for output.

## Minimal Build Size

You can see minimal build size (when you use just one function):

```sh
gzip-size dist/example.min.js | pretty-bytes
#=> 6.22 kB
```

### pkgs/core/examples/vite/README.md

## Reproduction of "format" problem

When I import the format function from date-fns package, the imported function triggers a Typescript warning,
saying 'format' cannot be used as a value because it was exported using 'export type'.

### pkgs/core/examples/webpack/README.md

# Usage with webpack 4.x

See [example.js], [fp.js], [misc.js] and [minimal.js] for source code examples.

See [package.json scripts](./package.json) for CLI usage.

[example.js]: ./example.js
[fp.js]: ./fp.js
[misc.js]: ./misc.js
[minimal.js]: ./minimal.js
[package.json scripts]: ./package.json

## Build example

```sh
npm install
npm run build
```

See `./dist` for the output.

## Minimal build size

You can see the build size stats by running `npm run stats-size`:

```
Minimal size: 1.41 kB
Format size: 6.18 kB
```

### pkgs/core/src/locale/af/snapshot.md

# Afrikaans (af) locale

## `format` and `parse`

| Title                           | Token string | Date                     | `format` result                                   | `parse` result           |
| ------------------------------- | ------------ | ------------------------ | ------------------------------------------------- | ------------------------ |
| Calendar year                   | yo           | 1987-02-11T12:13:14.015Z | 1987ste                                           | 1987-01-01T00:00:00.000Z |
|                                 |              | 0005-01-01T12:13:14.015Z | 5de                                               | 0005-01-01T00:00:00.000Z |
| Local week-numbering year       | Yo           | 1987-02-11T12:13:14.015Z | 1987ste                                           | 1986-12-28T00:00:00.000Z |
|                                 |              | 0005-01-01T12:13:14.015Z | 5de                                               | 0004-12-26T00:00:00.000Z |
| Quarter (formatting)            | Qo           | 2019-01-01T12:13:14.015Z | 1ste                                              | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-04-01T12:13:14.015Z | 2de                                               | 2019-04-01T00:00:00.000Z |
|                                 | QQQ          | 2019-01-01T12:13:14.015Z | K1                                                | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-04-01T12:13:14.015Z | K2                                                | 2019-04-01T00:00:00.000Z |
|                                 | QQQQ         | 2019-01-01T12:13:14.015Z | 1ste kwartaal                                     | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-04-01T12:13:14.015Z | 2de kwartaal                                      | 2019-04-01T00:00:00.000Z |
|                                 | QQQQQ        | 2019-01-01T12:13:14.015Z | 1                                                 | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-04-01T12:13:14.015Z | 2                                                 | 2019-04-01T00:00:00.000Z |
| Quarter (stand-alone)           | qo           | 2019-01-01T12:13:14.015Z | 1ste                                              | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-04-01T12:13:14.015Z | 2de                                               | 2019-04-01T00:00:00.000Z |
|                                 | qqq          | 2019-01-01T12:13:14.015Z | K1                                                | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-04-01T12:13:14.015Z | K2                                                | 2019-04-01T00:00:00.000Z |
|                                 | qqqq         | 2019-01-01T12:13:14.015Z | 1ste kwartaal                                     | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-04-01T12:13:14.015Z | 2de kwartaal                                      | 2019-04-01T00:00:00.000Z |
| Month (formatting)              | Mo           | 2019-01-11T12:13:14.015Z | 1ste                                              | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-02-11T12:13:14.015Z | 2de                                               | 2019-02-01T00:00:00.000Z |
|                                 |              | 2019-03-11T12:13:14.015Z | 3de                                               | 2019-03-01T00:00:00.000Z |
|                                 |              | 2019-04-10T12:13:14.015Z | 4de                                               | 2019-04-01T00:00:00.000Z |
|                                 |              | 2019-05-10T12:13:14.015Z | 5de                                               | 2019-05-01T00:00:00.000Z |
|                                 |              | 2019-06-10T12:13:14.015Z | 6de                                               | 2019-06-01T00:00:00.000Z |
|                                 |              | 2019-07-10T12:13:14.015Z | 7de                                               | 2019-07-01T00:00:00.000Z |
|                                 |              | 2019-08-10T12:13:14.015Z | 8ste                                              | 2019-08-01T00:00:00.000Z |
|                                 |              | 2019-09-10T12:13:14.015Z | 9de                                               | 2019-09-01T00:00:00.000Z |
|                                 |              | 2019-10-10T12:13:14.015Z | 10de                                              | 2019-10-01T00:00:00.000Z |
|                                 |              | 2019-11-10T12:13:14.015Z | 11de                                              | 2019-11-01T00:00:00.000Z |
|                                 |              | 2019-12-10T12:13:14.015Z | 12de                                              | 2019-12-01T00:00:00.000Z |
|                                 | MMM          | 2019-01-11T12:13:14.015Z | Jan                                               | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-02-11T12:13:14.015Z | Feb                                               | 2019-02-01T00:00:00.000Z |
|                                 |              | 2019-03-11T12:13:14.015Z | Mrt                                               | 2019-03-01T00:00:00.000Z |
|                                 |              | 2019-04-10T12:13:14.015Z | Apr                                               | 2019-04-01T00:00:00.000Z |
|                                 |              | 2019-05-10T12:13:14.015Z | Mei                                               | 2019-05-01T00:00:00.000Z |
|                                 |              | 2019-06-10T12:13:14.015Z | Jun                                               | 2019-06-01T00:00:00.000Z |
|                                 |              | 2019-07-10T12:13:14.015Z | Jul                                               | 2019-07-01T00:00:00.000Z |
|                                 |              | 2019-08-10T12:13:14.015Z | Aug                                               | 2019-08-01T00:00:00.000Z |
|                                 |              | 2019-09-10T12:13:14.015Z | Sep                                               | 2019-09-01T00:00:00.000Z |
|                                 |              | 2019-10-10T12:13:14.015Z | Okt                                               | 2019-10-01T00:00:00.000Z |
|                                 |              | 2019-11-10T12:13:14.015Z | Nov                                               | 2019-11-01T00:00:00.000Z |
|                                 |              | 2019-12-10T12:13:14.015Z | Des                                               | Invalid Date             |
|                                 | MMMM         | 2019-01-11T12:13:14.015Z | Januarie                                          | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-02-11T12:13:14.015Z | Februarie                                         | 2019-02-01T00:00:00.000Z |
|                                 |              | 2019-03-11T12:13:14.015Z | Maart                                             | Invalid Date             |
|                                 |              | 2019-04-10T12:13:14.015Z | April                                             | 2019-04-01T00:00:00.000Z |
|                                 |              | 2019-05-10T12:13:14.015Z | Mei                                               | 2019-05-01T00:00:00.000Z |
|                                 |              | 2019-06-10T12:13:14.015Z | Junie                                             | 2019-06-01T00:00:00.000Z |
|                                 |              | 2019-07-10T12:13:14.015Z | Julie                                             | 2019-07-01T00:00:00.000Z |
|                                 |              | 2019-08-10T12:13:14.015Z | Augustus                                          | 2019-08-01T00:00:00.000Z |
|                                 |              | 2019-09-10T12:13:14.015Z | September                                         | 2019-09-01T00:00:00.000Z |
|                                 |              | 2019-10-10T12:13:14.015Z | Oktober                                           | 2019-10-01T00:00:00.000Z |
|                                 |              | 2019-11-10T12:13:14.015Z | November                                          | 2019-11-01T00:00:00.000Z |
|                                 |              | 2019-12-10T12:13:14.015Z | Desember                                          | Invalid Date             |
|                                 | MMMMM        | 2019-01-11T12:13:14.015Z | J                                                 | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-02-11T12:13:14.015Z | F                                                 | 2019-02-01T00:00:00.000Z |
|                                 |              | 2019-03-11T12:13:14.015Z | M                                                 | 2019-03-01T00:00:00.000Z |
|                                 |              | 2019-04-10T12:13:14.015Z | A                                                 | 2019-04-01T00:00:00.000Z |
|                                 |              | 2019-05-10T12:13:14.015Z | M                                                 | 2019-03-01T00:00:00.000Z |
|                                 |              | 2019-06-10T12:13:14.015Z | J                                                 | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-07-10T12:13:14.015Z | J                                                 | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-08-10T12:13:14.015Z | A                                                 | 2019-04-01T00:00:00.000Z |
|                                 |              | 2019-09-10T12:13:14.015Z | S                                                 | 2019-09-01T00:00:00.000Z |
|                                 |              | 2019-10-10T12:13:14.015Z | O                                                 | 2019-10-01T00:00:00.000Z |
|                                 |              | 2019-11-10T12:13:14.015Z | N                                                 | 2019-11-01T00:00:00.000Z |
|                                 |              | 2019-12-10T12:13:14.015Z | D                                                 | 2019-12-01T00:00:00.000Z |
| Month (stand-alone)             | Lo           | 2019-01-11T12:13:14.015Z | 1ste                                              | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-02-11T12:13:14.015Z | 2de                                               | 2019-02-01T00:00:00.000Z |
|                                 |              | 2019-03-11T12:13:14.015Z | 3de                                               | 2019-03-01T00:00:00.000Z |
|                                 |              | 2019-04-10T12:13:14.015Z | 4de                                               | 2019-04-01T00:00:00.000Z |
|                                 |              | 2019-05-10T12:13:14.015Z | 5de                                               | 2019-05-01T00:00:00.000Z |
|                                 |              | 2019-06-10T12:13:14.015Z | 6de                                               | 2019-06-01T00:00:00.000Z |
|                                 |              | 2019-07-10T12:13:14.015Z | 7de                                               | 2019-07-01T00:00:00.000Z |
|                                 |              | 2019-08-10T12:13:14.015Z | 8ste                                              | 2019-08-01T00:00:00.000Z |
|                                 |              | 2019-09-10T12:13:14.015Z | 9de                                               | 2019-09-01T00:00:00.000Z |
|                                 |              | 2019-10-10T12:13:14.015Z | 10de                                              | 2019-10-01T00:00:00.000Z |
|                                 |              | 2019-11-10T12:13:14.015Z | 11de                                              | 2019-11-01T00:00:00.000Z |
|                                 |              | 2019-12-10T12:13:14.015Z | 12de                                              | 2019-12-01T00:00:00.000Z |
|                                 | LLL          | 2019-01-11T12:13:14.015Z | Jan                                               | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-02-11T12:13:14.015Z | Feb                                               | 2019-02-01T00:00:00.000Z |
|                                 |              | 2019-03-11T12:13:14.015Z | Mrt                                               | 2019-03-01T00:00:00.000Z |
|                                 |              | 2019-04-10T12:13:14.015Z | Apr                                               | 2019-04-01T00:00:00.000Z |
|                                 |              | 2019-05-10T12:13:14.015Z | Mei                                               | 2019-05-01T00:00:00.000Z |
|                                 |              | 2019-06-10T12:13:14.015Z | Jun                                               | 2019-06-01T00:00:00.000Z |
|                                 |              | 2019-07-10T12:13:14.015Z | Jul                                               | 2019-07-01T00:00:00.000Z |
|                                 |              | 2019-08-10T12:13:14.015Z | Aug                                               | 2019-08-01T00:00:00.000Z |
|                                 |              | 2019-09-10T12:13:14.015Z | Sep                                               | 2019-09-01T00:00:00.000Z |
|                                 |              | 2019-10-10T12:13:14.015Z | Okt                                               | 2019-10-01T00:00:00.000Z |
|                                 |              | 2019-11-10T12:13:14.015Z | Nov                                               | 2019-11-01T00:00:00.000Z |
|                                 |              | 2019-12-10T12:13:14.015Z | Des                                               | Invalid Date             |
|                                 | LLLL         | 2019-01-11T12:13:14.015Z | Januarie                                          | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-02-11T12:13:14.015Z | Februarie                                         | 2019-02-01T00:00:00.000Z |
|                                 |              | 2019-03-11T12:13:14.015Z | Maart                                             | Invalid Date             |
|                                 |              | 2019-04-10T12:13:14.015Z | April                                             | 2019-04-01T00:00:00.000Z |
|                                 |              | 2019-05-10T12:13:14.015Z | Mei                                               | 2019-05-01T00:00:00.000Z |
|                                 |              | 2019-06-10T12:13:14.015Z | Junie                                             | 2019-06-01T00:00:00.000Z |
|                                 |              | 2019-07-10T12:13:14.015Z | Julie                                             | 2019-07-01T00:00:00.000Z |
|                                 |              | 2019-08-10T12:13:14.015Z | Augustus                                          | 2019-08-01T00:00:00.000Z |
|                                 |              | 2019-09-10T12:13:14.015Z | September                                         | 2019-09-01T00:00:00.000Z |
|                                 |              | 2019-10-10T12:13:14.015Z | Oktober                                           | 2019-10-01T00:00:00.000Z |
|                                 |              | 2019-11-10T12:13:14.015Z | November                                          | 2019-11-01T00:00:00.000Z |
|                                 |              | 2019-12-10T12:13:14.015Z | Desember                                          | Invalid Date             |
|                                 | LLLLL        | 2019-01-11T12:13:14.015Z | J                                                 | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-02-11T12:13:14.015Z | F                                                 | 2019-02-01T00:00:00.000Z |
|                                 |              | 2019-03-11T12:13:14.015Z | M                                                 | 2019-03-01T00:00:00.000Z |
|                                 |              | 2019-04-10T12:13:14.015Z | A                                                 | 2019-04-01T00:00:00.000Z |
|                                 |              | 2019-05-10T12:13:14.015Z | M                                                 | 2019-03-01T00:00:00.000Z |
|                                 |              | 2019-06-10T12:13:14.015Z | J                                                 | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-07-10T12:13:14.015Z | J                                                 | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-08-10T12:13:14.015Z | A                                                 | 2019-04-01T00:00:00.000Z |
|                                 |              | 2019-09-10T12:13:14.015Z | S                                                 | 2019-09-01T00:00:00.000Z |
|                                 |              | 2019-10-10T12:13:14.015Z | O                                                 | 2019-10-01T00:00:00.000Z |
|                                 |              | 2019-11-10T12:13:14.015Z | N                                                 | 2019-11-01T00:00:00.000Z |
|                                 |              | 2019-12-10T12:13:14.015Z | D                                                 | 2019-12-01T00:00:00.000Z |
| Local week of year              | wo           | 2019-01-01T12:13:14.015Z | 1ste                                              | 2018-12-30T00:00:00.000Z |
|                                 |              | 2019-12-01T12:13:14.015Z | 49ste                                             | 2019-12-01T00:00:00.000Z |
| ISO week of year                | Io           | 2019-01-01T12:13:14.015Z | 1ste                                              | 2018-12-31T00:00:00.000Z |
|                                 |              | 2019-12-01T12:13:14.015Z | 48ste                                             | 2019-11-25T00:00:00.000Z |
| Day of month                    | do           | 2019-02-01T12:13:14.015Z | 1ste                                              | 2019-02-01T00:00:00.000Z |
|                                 |              | 2019-02-11T12:13:14.015Z | 11de                                              | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-28T12:13:14.015Z | 28ste                                             | 2019-02-28T00:00:00.000Z |
|                                 | do MMMM      | 2019-02-01T12:13:14.015Z | 1ste Februarie                                    | 2019-02-01T00:00:00.000Z |
|                                 |              | 2019-02-11T12:13:14.015Z | 11de Februarie                                    | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-28T12:13:14.015Z | 28ste Februarie                                   | 2019-02-28T00:00:00.000Z |
| Day of year                     | Do           | 2019-02-11T12:13:14.015Z | 42ste                                             | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-12-31T12:13:14.015Z | 365ste                                            | 2019-12-31T00:00:00.000Z |
| Day of week (formatting)        | E            | 2019-02-11T12:13:14.015Z | Maa                                               | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | Vry                                               | 2019-02-15T00:00:00.000Z |
|                                 | EE           | 2019-02-11T12:13:14.015Z | Maa                                               | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | Vry                                               | 2019-02-15T00:00:00.000Z |
|                                 | EEE          | 2019-02-11T12:13:14.015Z | Maa                                               | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | Vry                                               | 2019-02-15T00:00:00.000Z |
|                                 | EEEE         | 2019-02-11T12:13:14.015Z | Maandag                                           | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | Vrydag                                            | 2019-02-15T00:00:00.000Z |
|                                 | EEEEE        | 2019-02-11T12:13:14.015Z | M                                                 | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | V                                                 | 2019-02-15T00:00:00.000Z |
|                                 | EEEEEE       | 2019-02-11T12:13:14.015Z | Ma                                                | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | Vr                                                | 2019-02-15T00:00:00.000Z |
| ISO day of week (formatting)    | io           | 2019-02-11T12:13:14.015Z | 1ste                                              | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | 5de                                               | 2019-02-15T00:00:00.000Z |
|                                 | iii          | 2019-02-11T12:13:14.015Z | Maa                                               | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | Vry                                               | 2019-02-15T00:00:00.000Z |
|                                 | iiii         | 2019-02-11T12:13:14.015Z | Maandag                                           | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | Vrydag                                            | 2019-02-15T00:00:00.000Z |
|                                 | iiiii        | 2019-02-11T12:13:14.015Z | M                                                 | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | V                                                 | 2019-02-15T00:00:00.000Z |
|                                 | iiiiii       | 2019-02-11T12:13:14.015Z | Ma                                                | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | Vr                                                | 2019-02-15T00:00:00.000Z |
| Local day of week (formatting)  | eo           | 2019-02-11T12:13:14.015Z | 2de                                               | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | 6de                                               | 2019-02-15T00:00:00.000Z |
|                                 | eee          | 2019-02-11T12:13:14.015Z | Maa                                               | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | Vry                                               | 2019-02-15T00:00:00.000Z |
|                                 | eeee         | 2019-02-11T12:13:14.015Z | Maandag                                           | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | Vrydag                                            | 2019-02-15T00:00:00.000Z |
|                                 | eeeee        | 2019-02-11T12:13:14.015Z | M                                                 | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | V                                                 | 2019-02-15T00:00:00.000Z |
|                                 | eeeeee       | 2019-02-11T12:13:14.015Z | Ma                                                | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | Vr                                                | 2019-02-15T00:00:00.000Z |
| Local day of week (stand-alone) | co           | 2019-02-11T12:13:14.015Z | 2de                                               | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | 6de                                               | 2019-02-15T00:00:00.000Z |
|                                 | ccc          | 2019-02-11T12:13:14.015Z | Maa                                               | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | Vry                                               | 2019-02-15T00:00:00.000Z |
|                                 | cccc         | 2019-02-11T12:13:14.015Z | Maandag                                           | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | Vrydag                                            | 2019-02-15T00:00:00.000Z |
|                                 | ccccc        | 2019-02-11T12:13:14.015Z | M                                                 | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | V                                                 | 2019-02-15T00:00:00.000Z |
|                                 | cccccc       | 2019-02-11T12:13:14.015Z | Ma                                                | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | Vr                                                | 2019-02-15T00:00:00.000Z |
| AM, PM                          | a            | 2019-02-11T11:13:14.015Z | vm                                                | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-11T14:13:14.015Z | nm                                                | 2019-02-11T12:00:00.000Z |
|                                 |              | 2019-02-11T19:13:14.015Z | nm                                                | 2019-02-11T12:00:00.000Z |
|                                 |              | 2019-02-11T02:13:14.015Z | vm                                                | 2019-02-11T00:00:00.000Z |
|                                 | aa           | 2019-02-11T11:13:14.015Z | vm                                                | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-11T14:13:14.015Z | nm                                                | 2019-02-11T12:00:00.000Z |
|                                 |              | 2019-02-11T19:13:14.015Z | nm                                                | 2019-02-11T12:00:00.000Z |
|                                 |              | 2019-02-11T02:13:14.015Z | vm                                                | 2019-02-11T00:00:00.000Z |
|                                 | aaa          | 2019-02-11T11:13:14.015Z | vm                                                | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-11T14:13:14.015Z | nm                                                | 2019-02-11T12:00:00.000Z |
|                                 |              | 2019-02-11T19:13:14.015Z | nm                                                | 2019-02-11T12:00:00.000Z |
|                                 |              | 2019-02-11T02:13:14.015Z | vm                                                | 2019-02-11T00:00:00.000Z |
|                                 | aaaa         | 2019-02-11T11:13:14.015Z | vm                                                | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-11T14:13:14.015Z | nm                                                | 2019-02-11T12:00:00.000Z |
|                                 |              | 2019-02-11T19:13:14.015Z | nm                                                | 2019-02-11T12:00:00.000Z |
|                                 |              | 2019-02-11T02:13:14.015Z | vm                                                | 2019-02-11T00:00:00.000Z |
|                                 | aaaaa        | 2019-02-11T11:13:14.015Z | vm                                                | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-11T14:13:14.015Z | nm                                                | 2019-02-11T12:00:00.000Z |
|                                 |              | 2019-02-11T19:13:14.015Z | nm                                                | 2019-02-11T12:00:00.000Z |
|                                 |              | 2019-02-11T02:13:14.015Z | vm                                                | 2019-02-11T00:00:00.000Z |
| AM, PM, noon, midnight          | b            | 2019-02-11T11:13:14.015Z | vm                                                | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-11T14:13:14.015Z | nm                                                | 2019-02-11T12:00:00.000Z |
|                                 |              | 2019-02-11T19:13:14.015Z | nm                                                | 2019-02-11T12:00:00.000Z |
|                                 |              | 2019-02-11T02:13:14.015Z | vm                                                | 2019-02-11T00:00:00.000Z |
|                                 | bb           | 2019-02-11T11:13:14.015Z | vm                                                | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-11T14:13:14.015Z | nm                                                | 2019-02-11T12:00:00.000Z |
|                                 |              | 2019-02-11T19:13:14.015Z | nm                                                | 2019-02-11T12:00:00.000Z |
|                                 |              | 2019-02-11T02:13:14.015Z | vm                                                | 2019-02-11T00:00:00.000Z |
|                                 | bbb          | 2019-02-11T11:13:14.015Z | vm                                                | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-11T14:13:14.015Z | nm                                                | 2019-02-11T12:00:00.000Z |
|                                 |              | 2019-02-11T19:13:14.015Z | nm                                                | 2019-02-11T12:00:00.000Z |
|                                 |              | 2019-02-11T02:13:14.015Z | vm                                                | 2019-02-11T00:00:00.000Z |
|                                 | bbbb         | 2019-02-11T11:13:14.015Z | vm                                                | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-11T14:13:14.015Z | nm                                                | 2019-02-11T12:00:00.000Z |
|                                 |              | 2019-02-11T19:13:14.015Z | nm                                                | 2019-02-11T12:00:00.000Z |
|                                 |              | 2019-02-11T02:13:14.015Z | vm                                                | 2019-02-11T00:00:00.000Z |
|                                 | bbbbb        | 2019-02-11T11:13:14.015Z | vm                                                | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-11T14:13:14.015Z | nm                                                | 2019-02-11T12:00:00.000Z |
|                                 |              | 2019-02-11T19:13:14.015Z | nm                                                | 2019-02-11T12:00:00.000Z |
|                                 |              | 2019-02-11T02:13:14.015Z | vm                                                | 2019-02-11T00:00:00.000Z |
| Flexible day period             | B            | 2019-02-11T11:13:14.015Z | uur die oggend                                    | 2019-02-11T04:00:00.000Z |
|                                 |              | 2019-02-11T14:13:14.015Z | uur die middag                                    | 2019-02-11T12:00:00.000Z |
|                                 |              | 2019-02-11T19:13:14.015Z | uur die aand                                      | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-11T02:13:14.015Z | uur die aand                                      | 2019-02-11T00:00:00.000Z |
|                                 | BB           | 2019-02-11T11:13:14.015Z | uur die oggend                                    | 2019-02-11T04:00:00.000Z |
|                                 |              | 2019-02-11T14:13:14.015Z | uur die middag                                    | 2019-02-11T12:00:00.000Z |
|                                 |              | 2019-02-11T19:13:14.015Z | uur die aand                                      | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-11T02:13:14.015Z | uur die aand                                      | 2019-02-11T00:00:00.000Z |
|                                 | BBB          | 2019-02-11T11:13:14.015Z | uur die oggend                                    | 2019-02-11T04:00:00.000Z |
|                                 |              | 2019-02-11T14:13:14.015Z | uur die middag                                    | 2019-02-11T12:00:00.000Z |
|                                 |              | 2019-02-11T19:13:14.015Z | uur die aand                                      | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-11T02:13:14.015Z | uur die aand                                      | 2019-02-11T00:00:00.000Z |
|                                 | BBBB         | 2019-02-11T11:13:14.015Z | uur die oggend                                    | 2019-02-11T04:00:00.000Z |
|                                 |              | 2019-02-11T14:13:14.015Z | uur die middag                                    | 2019-02-11T12:00:00.000Z |
|                                 |              | 2019-02-11T19:13:14.015Z | uur die aand                                      | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-11T02:13:14.015Z | uur die aand                                      | 2019-02-11T00:00:00.000Z |
|                                 | BBBBB        | 2019-02-11T11:13:14.015Z | uur die oggend                                    | 2019-02-11T04:00:00.000Z |
|                                 |              | 2019-02-11T14:13:14.015Z | uur die middag                                    | 2019-02-11T12:00:00.000Z |
|                                 |              | 2019-02-11T19:13:14.015Z | uur die aand                                      | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-11T02:13:14.015Z | uur die aand                                      | 2019-02-11T00:00:00.000Z |
| Hour [1-12]                     | ho           | 2019-02-11T11:13:14.015Z | 11de                                              | 2019-02-11T11:00:00.000Z |
|                                 |              | 2019-02-11T23:13:14.015Z | 11de                                              | 2019-02-11T23:00:00.000Z |
| Hour [0-23]                     | Ho           | 2019-02-11T11:13:14.015Z | 11de                                              | 2019-02-11T11:00:00.000Z |
|                                 |              | 2019-02-11T23:13:14.015Z | 23ste                                             | 2019-02-11T23:00:00.000Z |
| Hour [0-11]                     | Ko           | 2019-02-11T11:13:14.015Z | 11de                                              | 2019-02-11T11:00:00.000Z |
|                                 |              | 2019-02-11T23:13:14.015Z | 11de                                              | 2019-02-11T23:00:00.000Z |
| Hour [1-24]                     | ko           | 2019-02-11T11:13:14.015Z | 11de                                              | 2019-02-11T11:00:00.000Z |
|                                 |              | 2019-02-11T23:13:14.015Z | 23ste                                             | 2019-02-11T23:00:00.000Z |
| Minute                          | mo           | 2019-01-01T12:01:14.015Z | 1ste                                              | 2019-01-01T12:01:00.000Z |
|                                 |              | 2019-04-01T12:55:14.015Z | 55ste                                             | 2019-04-01T12:55:00.000Z |
| Second                          | so           | 2019-01-01T12:13:01.015Z | 1ste                                              | 2019-01-01T12:13:01.000Z |
|                                 |              | 2019-04-01T12:13:55.015Z | 55ste                                             | 2019-04-01T12:13:55.000Z |
| Long localized date             | P            | 1987-01-11T12:13:14.015Z | 1987/01/11                                        | 1987-01-11T00:00:00.000Z |
|                                 |              | 1987-02-11T12:13:14.015Z | 1987/02/11                                        | 1987-02-11T00:00:00.000Z |
|                                 |              | 1987-03-11T12:13:14.015Z | 1987/03/11                                        | 1987-03-11T00:00:00.000Z |
|                                 |              | 1987-04-11T12:13:14.015Z | 1987/04/11                                        | 1987-04-11T00:00:00.000Z |
|                                 |              | 1453-05-29T23:59:59.999Z | 1453/05/29                                        | 1453-05-29T00:00:00.000Z |
|                                 |              | 1987-06-11T12:13:14.015Z | 1987/06/11                                        | 1987-06-11T00:00:00.000Z |
|                                 |              | 1987-07-11T12:13:14.015Z | 1987/07/11                                        | 1987-07-11T00:00:00.000Z |
|                                 |              | 1987-08-11T12:13:14.015Z | 1987/08/11                                        | 1987-08-11T00:00:00.000Z |
|                                 |              | 1987-09-11T12:13:14.015Z | 1987/09/11                                        | 1987-09-11T00:00:00.000Z |
|                                 |              | 1987-10-11T12:13:14.015Z | 1987/10/11                                        | 1987-10-11T00:00:00.000Z |
|                                 |              | 1987-11-11T12:13:14.015Z | 1987/11/11                                        | 1987-11-11T00:00:00.000Z |
|                                 |              | 1987-12-11T12:13:14.015Z | 1987/12/11                                        | 1987-12-11T00:00:00.000Z |
|                                 | PP           | 1987-01-11T12:13:14.015Z | 11 Jan 1987                                       | 1987-01-11T00:00:00.000Z |
|                                 |              | 1987-02-11T12:13:14.015Z | 11 Feb 1987                                       | 1987-02-11T00:00:00.000Z |
|                                 |              | 1987-03-11T12:13:14.015Z | 11 Mrt 1987                                       | 1987-03-11T00:00:00.000Z |
|                                 |              | 1987-04-11T12:13:14.015Z | 11 Apr 1987                                       | 1987-04-11T00:00:00.000Z |
|                                 |              | 1453-05-29T23:59:59.999Z | 29 Mei 1453                                       | 1453-05-29T00:00:00.000Z |
|                                 |              | 1987-06-11T12:13:14.015Z | 11 Jun 1987                                       | 1987-06-11T00:00:00.000Z |
|                                 |              | 1987-07-11T12:13:14.015Z | 11 Jul 1987                                       | 1987-07-11T00:00:00.000Z |
|                                 |              | 1987-08-11T12:13:14.015Z | 11 Aug 1987                                       | 1987-08-11T00:00:00.000Z |
|                                 |              | 1987-09-11T12:13:14.015Z | 11 Sep 1987                                       | 1987-09-11T00:00:00.000Z |
|                                 |              | 1987-10-11T12:13:14.015Z | 11 Okt 1987                                       | 1987-10-11T00:00:00.000Z |
|                                 |              | 1987-11-11T12:13:14.015Z | 11 Nov 1987                                       | 1987-11-11T00:00:00.000Z |
|                                 |              | 1987-12-11T12:13:14.015Z | 11 Des 1987                                       | Invalid Date             |
|                                 | PPP          | 1987-01-11T12:13:14.015Z | 11 Januarie 1987                                  | 1987-01-11T00:00:00.000Z |
|                                 |              | 1987-02-11T12:13:14.015Z | 11 Februarie 1987                                 | 1987-02-11T00:00:00.000Z |
|                                 |              | 1987-03-11T12:13:14.015Z | 11 Maart 1987                                     | Invalid Date             |
|                                 |              | 1987-04-11T12:13:14.015Z | 11 April 1987                                     | 1987-04-11T00:00:00.000Z |
|                                 |              | 1453-05-29T23:59:59.999Z | 29 Mei 1453                                       | 1453-05-29T00:00:00.000Z |
|                                 |              | 1987-06-11T12:13:14.015Z | 11 Junie 1987                                     | 1987-06-11T00:00:00.000Z |
|                                 |              | 1987-07-11T12:13:14.015Z | 11 Julie 1987                                     | 1987-07-11T00:00:00.000Z |
|                                 |              | 1987-08-11T12:13:14.015Z | 11 Augustus 1987                                  | 1987-08-11T00:00:00.000Z |
|                                 |              | 1987-09-11T12:13:14.015Z | 11 September 1987                                 | 1987-09-11T00:00:00.000Z |
|                                 |              | 1987-10-11T12:13:14.015Z | 11 Oktober 1987                                   | 1987-10-11T00:00:00.000Z |
|                                 |              | 1987-11-11T12:13:14.015Z | 11 November 1987                                  | 1987-11-11T00:00:00.000Z |
|                                 |              | 1987-12-11T12:13:14.015Z | 11 Desember 1987                                  | Invalid Date             |
|                                 | PPPP         | 1987-01-11T12:13:14.015Z | Sondag, 11 Januarie 1987                          | 1987-01-11T00:00:00.000Z |
|                                 |              | 1987-02-11T12:13:14.015Z | Woensdag, 11 Februarie 1987                       | 1987-02-11T00:00:00.000Z |
|                                 |              | 1987-03-11T12:13:14.015Z | Woensdag, 11 Maart 1987                           | Invalid Date             |
|                                 |              | 1987-04-11T12:13:14.015Z | Saterdag, 11 April 1987                           | 1987-04-11T00:00:00.000Z |
|                                 |              | 1453-05-29T23:59:59.999Z | Sondag, 29 Mei 1453                               | 1453-05-29T00:00:00.000Z |
|                                 |              | 1987-06-11T12:13:14.015Z | Donderdag, 11 Junie 1987                          | 1987-06-11T00:00:00.000Z |
|                                 |              | 1987-07-11T12:13:14.015Z | Saterdag, 11 Julie 1987                           | 1987-07-11T00:00:00.000Z |
|                                 |              | 1987-08-11T12:13:14.015Z | Dinsdag, 11 Augustus 1987                         | 1987-08-11T00:00:00.000Z |
|                                 |              | 1987-09-11T12:13:14.015Z | Vrydag, 11 September 1987                         | 1987-09-11T00:00:00.000Z |
|                                 |              | 1987-10-11T12:13:14.015Z | Sondag, 11 Oktober 1987                           | 1987-10-11T00:00:00.000Z |
|                                 |              | 1987-11-11T12:13:14.015Z | Woensdag, 11 November 1987                        | 1987-11-11T00:00:00.000Z |
|                                 |              | 1987-12-11T12:13:14.015Z | Vrydag, 11 Desember 1987                          | Invalid Date             |
| Long localized time             | p            | 1987-01-11T12:13:14.015Z | 12:13                                             | 1987-01-11T12:13:00.000Z |
|                                 |              | 1987-02-11T12:13:14.015Z | 12:13                                             | 1987-02-11T12:13:00.000Z |
|                                 |              | 1987-03-11T12:13:14.015Z | 12:13                                             | 1987-03-11T12:13:00.000Z |
|                                 |              | 1987-04-11T12:13:14.015Z | 12:13                                             | 1987-04-11T12:13:00.000Z |
|                                 |              | 1453-05-29T23:59:59.999Z | 23:59                                             | 1453-05-29T23:59:00.000Z |
|                                 |              | 1987-06-11T12:13:14.015Z | 12:13                                             | 1987-06-11T12:13:00.000Z |
|                                 |              | 1987-07-11T12:13:14.015Z | 12:13                                             | 1987-07-11T12:13:00.000Z |
|                                 |              | 1987-08-11T12:13:14.015Z | 12:13                                             | 1987-08-11T12:13:00.000Z |
|                                 |              | 1987-09-11T12:13:14.015Z | 12:13                                             | 1987-09-11T12:13:00.000Z |
|                                 |              | 1987-10-11T12:13:14.015Z | 12:13                                             | 1987-10-11T12:13:00.000Z |
|                                 |              | 1987-11-11T12:13:14.015Z | 12:13                                             | 1987-11-11T12:13:00.000Z |
|                                 |              | 1987-12-11T12:13:14.015Z | 12:13                                             | 1987-12-11T12:13:00.000Z |
|                                 | pp           | 1987-01-11T12:13:14.015Z | 12:13:14                                          | 1987-01-11T12:13:14.000Z |
|                                 |              | 1987-02-11T12:13:14.015Z | 12:13:14                                          | 1987-02-11T12:13:14.000Z |
|                                 |              | 1987-03-11T12:13:14.015Z | 12:13:14                                          | 1987-03-11T12:13:14.000Z |
|                                 |              | 1987-04-11T12:13:14.015Z | 12:13:14                                          | 1987-04-11T12:13:14.000Z |
|                                 |              | 1453-05-29T23:59:59.999Z | 23:59:59                                          | 1453-05-29T23:59:59.000Z |
|                                 |              | 1987-06-11T12:13:14.015Z | 12:13:14                                          | 1987-06-11T12:13:14.000Z |
|                                 |              | 1987-07-11T12:13:14.015Z | 12:13:14                                          | 1987-07-11T12:13:14.000Z |
|                                 |              | 1987-08-11T12:13:14.015Z | 12:13:14                                          | 1987-08-11T12:13:14.000Z |
|                                 |              | 1987-09-11T12:13:14.015Z | 12:13:14                                          | 1987-09-11T12:13:14.000Z |
|                                 |              | 1987-10-11T12:13:14.015Z | 12:13:14                                          | 1987-10-11T12:13:14.000Z |
|                                 |              | 1987-11-11T12:13:14.015Z | 12:13:14                                          | 1987-11-11T12:13:14.000Z |
|                                 |              | 1987-12-11T12:13:14.015Z | 12:13:14                                          | 1987-12-11T12:13:14.000Z |
|                                 | ppp          | 1987-01-11T12:13:14.015Z | 12:13:14 GMT+0                                    | Errored                  |
|                                 |              | 1987-02-11T12:13:14.015Z | 12:13:14 GMT+0                                    | Errored                  |
|                                 |              | 1987-03-11T12:13:14.015Z | 12:13:14 GMT+0                                    | Errored                  |
|                                 |              | 1987-04-11T12:13:14.015Z | 12:13:14 GMT+0                                    | Errored                  |
|                                 |              | 1453-05-29T23:59:59.999Z | 23:59:59 GMT+0                                    | Errored                  |
|                                 |              | 1987-06-11T12:13:14.015Z | 12:13:14 GMT+0                                    | Errored                  |
|                                 |              | 1987-07-11T12:13:14.015Z | 12:13:14 GMT+0                                    | Errored                  |
|                                 |              | 1987-08-11T12:13:14.015Z | 12:13:14 GMT+0                                    | Errored                  |
|                                 |              | 1987-09-11T12:13:14.015Z | 12:13:14 GMT+0                                    | Errored                  |
|                                 |              | 1987-10-11T12:13:14.015Z | 12:13:14 GMT+0                                    | Errored                  |
|                                 |              | 1987-11-11T12:13:14.015Z | 12:13:14 GMT+0                                    | Errored                  |
|                                 |              | 1987-12-11T12:13:14.015Z | 12:13:14 GMT+0                                    | Errored                  |
|                                 | pppp         | 1987-01-11T12:13:14.015Z | 12:13:14 GMT+00:00                                | Errored                  |
|                                 |              | 1987-02-11T12:13:14.015Z | 12:13:14 GMT+00:00                                | Errored                  |
|                                 |              | 1987-03-11T12:13:14.015Z | 12:13:14 GMT+00:00                                | Errored                  |
|                                 |              | 1987-04-11T12:13:14.015Z | 12:13:14 GMT+00:00                                | Errored                  |
|                                 |              | 1453-05-29T23:59:59.999Z | 23:59:59 GMT+00:00                                | Errored                  |
|                                 |              | 1987-06-11T12:13:14.015Z | 12:13:14 GMT+00:00                                | Errored                  |
|                                 |              | 1987-07-11T12:13:14.015Z | 12:13:14 GMT+00:00                                | Errored                  |
|                                 |              | 1987-08-11T12:13:14.015Z | 12:13:14 GMT+00:00                                | Errored                  |
|                                 |              | 1987-09-11T12:13:14.015Z | 12:13:14 GMT+00:00                                | Errored                  |
|                                 |              | 1987-10-11T12:13:14.015Z | 12:13:14 GMT+00:00                                | Errored                  |
|                                 |              | 1987-11-11T12:13:14.015Z | 12:13:14 GMT+00:00                                | Errored                  |
|                                 |              | 1987-12-11T12:13:14.015Z | 12:13:14 GMT+00:00                                | Errored                  |
| Combination of date and time    | Pp           | 1987-01-11T12:13:14.015Z | 1987/01/11, 12:13                                 | 1987-01-11T12:13:00.000Z |
|                                 |              | 1987-02-11T12:13:14.015Z | 1987/02/11, 12:13                                 | 1987-02-11T12:13:00.000Z |
|                                 |              | 1987-03-11T12:13:14.015Z | 1987/03/11, 12:13                                 | 1987-03-11T12:13:00.000Z |
|                                 |              | 1987-04-11T12:13:14.015Z | 1987/04/11, 12:13                                 | 1987-04-11T12:13:00.000Z |
|                                 |              | 1453-05-29T23:59:59.999Z | 1453/05/29, 23:59                                 | 1453-05-29T23:59:00.000Z |
|                                 |              | 1987-06-11T12:13:14.015Z | 1987/06/11, 12:13                                 | 1987-06-11T12:13:00.000Z |
|                                 |              | 1987-07-11T12:13:14.015Z | 1987/07/11, 12:13                                 | 1987-07-11T12:13:00.000Z |
|                                 |              | 1987-08-11T12:13:14.015Z | 1987/08/11, 12:13                                 | 1987-08-11T12:13:00.000Z |
|                                 |              | 1987-09-11T12:13:14.015Z | 1987/09/11, 12:13                                 | 1987-09-11T12:13:00.000Z |
|                                 |              | 1987-10-11T12:13:14.015Z | 1987/10/11, 12:13                                 | 1987-10-11T12:13:00.000Z |
|                                 |              | 1987-11-11T12:13:14.015Z | 1987/11/11, 12:13                                 | 1987-11-11T12:13:00.000Z |
|                                 |              | 1987-12-11T12:13:14.015Z | 1987/12/11, 12:13                                 | 1987-12-11T12:13:00.000Z |
|                                 | PPpp         | 1987-01-11T12:13:14.015Z | 11 Jan 1987, 12:13:14                             | 1987-01-11T12:13:14.000Z |
|                                 |              | 1987-02-11T12:13:14.015Z | 11 Feb 1987, 12:13:14                             | 1987-02-11T12:13:14.000Z |
|                                 |              | 1987-03-11T12:13:14.015Z | 11 Mrt 1987, 12:13:14                             | 1987-03-11T12:13:14.000Z |
|                                 |              | 1987-04-11T12:13:14.015Z | 11 Apr 1987, 12:13:14                             | 1987-04-11T12:13:14.000Z |
|                                 |              | 1453-05-29T23:59:59.999Z | 29 Mei 1453, 23:59:59                             | 1453-05-29T23:59:59.000Z |
|                                 |              | 1987-06-11T12:13:14.015Z | 11 Jun 1987, 12:13:14                             | 1987-06-11T12:13:14.000Z |
|                                 |              | 1987-07-11T12:13:14.015Z | 11 Jul 1987, 12:13:14                             | 1987-07-11T12:13:14.000Z |
|                                 |              | 1987-08-11T12:13:14.015Z | 11 Aug 1987, 12:13:14                             | 1987-08-11T12:13:14.000Z |
|                                 |              | 1987-09-11T12:13:14.015Z | 11 Sep 1987, 12:13:14                             | 1987-09-11T12:13:14.000Z |
|                                 |              | 1987-10-11T12:13:14.015Z | 11 Okt 1987, 12:13:14                             | 1987-10-11T12:13:14.000Z |
|                                 |              | 1987-11-11T12:13:14.015Z | 11 Nov 1987, 12:13:14                             | 1987-11-11T12:13:14.000Z |
|                                 |              | 1987-12-11T12:13:14.015Z | 11 Des 1987, 12:13:14                             | Invalid Date             |
|                                 | PPPppp       | 1987-01-11T12:13:14.015Z | 11 Januarie 1987 om 12:13:14 GMT+0                | Errored                  |
|                                 |              | 1987-02-11T12:13:14.015Z | 11 Februarie 1987 om 12:13:14 GMT+0               | Errored                  |
|                                 |              | 1987-03-11T12:13:14.015Z | 11 Maart 1987 om 12:13:14 GMT+0                   | Errored                  |
|                                 |              | 1987-04-11T12:13:14.015Z | 11 April 1987 om 12:13:14 GMT+0                   | Errored                  |
|                                 |              | 1453-05-29T23:59:59.999Z | 29 Mei 1453 om 23:59:59 GMT+0                     | Errored                  |
|                                 |              | 1987-06-11T12:13:14.015Z | 11 Junie 1987 om 12:13:14 GMT+0                   | Errored                  |
|                                 |              | 1987-07-11T12:13:14.015Z | 11 Julie 1987 om 12:13:14 GMT+0                   | Errored                  |
|                                 |              | 1987-08-11T12:13:14.015Z | 11 Augustus 1987 om 12:13:14 GMT+0                | Errored                  |
|                                 |              | 1987-09-11T12:13:14.015Z | 11 September 1987 om 12:13:14 GMT+0               | Errored                  |
|                                 |              | 1987-10-11T12:13:14.015Z | 11 Oktober 1987 om 12:13:14 GMT+0                 | Errored                  |
|                                 |              | 1987-11-11T12:13:14.015Z | 11 November 1987 om 12:13:14 GMT+0                | Errored                  |
|                                 |              | 1987-12-11T12:13:14.015Z | 11 Desember 1987 om 12:13:14 GMT+0                | Errored                  |
|                                 | PPPPpppp     | 1987-01-11T12:13:14.015Z | Sondag, 11 Januarie 1987 om 12:13:14 GMT+00:00    | Errored                  |
|                                 |              | 1987-02-11T12:13:14.015Z | Woensdag, 11 Februarie 1987 om 12:13:14 GMT+00:00 | Errored                  |
|                                 |              | 1987-03-11T12:13:14.015Z | Woensdag, 11 Maart 1987 om 12:13:14 GMT+00:00     | Errored                  |
|                                 |              | 1987-04-11T12:13:14.015Z | Saterdag, 11 April 1987 om 12:13:14 GMT+00:00     | Errored                  |
|                                 |              | 1453-05-29T23:59:59.999Z | Sondag, 29 Mei 1453 om 23:59:59 GMT+00:00         | Errored                  |
|                                 |              | 1987-06-11T12:13:14.015Z | Donderdag, 11 Junie 1987 om 12:13:14 GMT+00:00    | Errored                  |
|                                 |              | 1987-07-11T12:13:14.015Z | Saterdag, 11 Julie 1987 om 12:13:14 GMT+00:00     | Errored                  |
|                                 |              | 1987-08-11T12:13:14.015Z | Dinsdag, 11 Augustus 1987 om 12:13:14 GMT+00:00   | Errored                  |
|                                 |              | 1987-09-11T12:13:14.015Z | Vrydag, 11 September 1987 om 12:13:14 GMT+00:00   | Errored                  |
|                                 |              | 1987-10-11T12:13:14.015Z | Sondag, 11 Oktober 1987 om 12:13:14 GMT+00:00     | Errored                  |
|                                 |              | 1987-11-11T12:13:14.015Z | Woensdag, 11 November 1987 om 12:13:14 GMT+00:00  | Errored                  |
|                                 |              | 1987-12-11T12:13:14.015Z | Vrydag, 11 Desember 1987 om 12:13:14 GMT+00:00    | Errored                  |

## `formatDistance`

If now is January 1st, 2000, 00:00.

| Date                     | Result              | `includeSeconds: true` | `addSuffix: true`          |
| ------------------------ | ------------------- | ---------------------- | -------------------------- |
| 2006-01-01T00:00:00.000Z | ongeveer 6 jaar     | ongeveer 6 jaar        | oor ongeveer 6 jaar        |
| 2005-01-01T00:00:00.000Z | ongeveer 5 jaar     | ongeveer 5 jaar        | oor ongeveer 5 jaar        |
| 2004-01-01T00:00:00.000Z | ongeveer 4 jaar     | ongeveer 4 jaar        | oor ongeveer 4 jaar        |
| 2003-01-01T00:00:00.000Z | ongeveer 3 jaar     | ongeveer 3 jaar        | oor ongeveer 3 jaar        |
| 2002-01-01T00:00:00.000Z | ongeveer 2 jaar     | ongeveer 2 jaar        | oor ongeveer 2 jaar        |
| 2001-06-01T00:00:00.000Z | meer as 1 jaar      | meer as 1 jaar         | oor meer as 1 jaar         |
| 2001-02-01T00:00:00.000Z | ongeveer 1 jaar     | ongeveer 1 jaar        | oor ongeveer 1 jaar        |
| 2001-01-01T00:00:00.000Z | ongeveer 1 jaar     | ongeveer 1 jaar        | oor ongeveer 1 jaar        |
| 2000-06-01T00:00:00.000Z | 5 maande            | 5 maande               | oor 5 maande               |
| 2000-03-01T00:00:00.000Z | 2 maande            | 2 maande               | oor 2 maande               |
| 2000-02-01T00:00:00.000Z | ongeveer 1 maand    | ongeveer 1 maand       | oor ongeveer 1 maand       |
| 2000-01-15T00:00:00.000Z | 14 dae              | 14 dae                 | oor 14 dae                 |
| 2000-01-02T00:00:00.000Z | 1 dag               | 1 dag                  | oor 1 dag                  |
| 2000-01-01T06:00:00.000Z | ongeveer 6 ure      | ongeveer 6 ure         | oor ongeveer 6 ure         |
| 2000-01-01T01:00:00.000Z | ongeveer 1 uur      | ongeveer 1 uur         | oor ongeveer 1 uur         |
| 2000-01-01T00:45:00.000Z | ongeveer 1 uur      | ongeveer 1 uur         | oor ongeveer 1 uur         |
| 2000-01-01T00:30:00.000Z | 30 minute           | 30 minute              | oor 30 minute              |
| 2000-01-01T00:15:00.000Z | 15 minute           | 15 minute              | oor 15 minute              |
| 2000-01-01T00:01:00.000Z | 'n minuut           | 'n minuut              | oor 'n minuut              |
| 2000-01-01T00:00:25.000Z | minder as 'n minuut | 'n halwe minuut        | oor minder as 'n minuut    |
| 2000-01-01T00:00:15.000Z | minder as 'n minuut | minder as 20 sekondes  | oor minder as 'n minuut    |
| 2000-01-01T00:00:05.000Z | minder as 'n minuut | minder as 10 sekondes  | oor minder as 'n minuut    |
| 2000-01-01T00:00:00.000Z | minder as 'n minuut | minder as 5 sekondes   | minder as 'n minuut gelede |
| 1999-12-31T23:59:55.000Z | minder as 'n minuut | minder as 10 sekondes  | minder as 'n minuut gelede |
| 1999-12-31T23:59:45.000Z | minder as 'n minuut | minder as 20 sekondes  | minder as 'n minuut gelede |
| 1999-12-31T23:59:35.000Z | minder as 'n minuut | 'n halwe minuut        | minder as 'n minuut gelede |
| 1999-12-31T23:59:00.000Z | 'n minuut           | 'n minuut              | 'n minuut gelede           |
| 1999-12-31T23:45:00.000Z | 15 minute           | 15 minute              | 15 minute gelede           |
| 1999-12-31T23:30:00.000Z | 30 minute           | 30 minute              | 30 minute gelede           |
| 1999-12-31T23:15:00.000Z | ongeveer 1 uur      | ongeveer 1 uur         | ongeveer 1 uur gelede      |
| 1999-12-31T23:00:00.000Z | ongeveer 1 uur      | ongeveer 1 uur         | ongeveer 1 uur gelede      |
| 1999-12-31T18:00:00.000Z | ongeveer 6 ure      | ongeveer 6 ure         | ongeveer 6 ure gelede      |
| 1999-12-30T00:00:00.000Z | 2 dae               | 2 dae                  | 2 dae gelede               |
| 1999-12-15T00:00:00.000Z | 17 dae              | 17 dae                 | 17 dae gelede              |
| 1999-12-01T00:00:00.000Z | ongeveer 1 maand    | ongeveer 1 maand       | ongeveer 1 maand gelede    |
| 1999-11-01T00:00:00.000Z | 2 maande            | 2 maande               | 2 maande gelede            |
| 1999-06-01T00:00:00.000Z | 7 maande            | 7 maande               | 7 maande gelede            |
| 1999-01-01T00:00:00.000Z | ongeveer 1 jaar     | ongeveer 1 jaar        | ongeveer 1 jaar gelede     |
| 1998-12-01T00:00:00.000Z | ongeveer 1 jaar     | ongeveer 1 jaar        | ongeveer 1 jaar gelede     |
| 1998-06-01T00:00:00.000Z | meer as 1 jaar      | meer as 1 jaar         | meer as 1 jaar gelede      |
| 1998-01-01T00:00:00.000Z | ongeveer 2 jaar     | ongeveer 2 jaar        | ongeveer 2 jaar gelede     |
| 1997-01-01T00:00:00.000Z | ongeveer 3 jaar     | ongeveer 3 jaar        | ongeveer 3 jaar gelede     |
| 1996-01-01T00:00:00.000Z | ongeveer 4 jaar     | ongeveer 4 jaar        | ongeveer 4 jaar gelede     |
| 1995-01-01T00:00:00.000Z | ongeveer 5 jaar     | ongeveer 5 jaar        | ongeveer 5 jaar gelede     |
| 1994-01-01T00:00:00.000Z | ongeveer 6 jaar     | ongeveer 6 jaar        | ongeveer 6 jaar gelede     |

## `formatDistanceStrict`

If now is January 1st, 2000, 00:00.

| Date                     | Result      | `addSuffix: true`  | With forced unit (i.e. `hour`) |
| ------------------------ | ----------- | ------------------ | ------------------------------ |
| 2006-01-01T00:00:00.000Z | 6 jaar      | oor 6 jaar         | 52608 ure                      |
| 2005-01-01T00:00:00.000Z | 5 jaar      | oor 5 jaar         | 43848 ure                      |
| 2004-01-01T00:00:00.000Z | 4 jaar      | oor 4 jaar         | 35064 ure                      |
| 2003-01-01T00:00:00.000Z | 3 jaar      | oor 3 jaar         | 26304 ure                      |
| 2002-01-01T00:00:00.000Z | 2 jaar      | oor 2 jaar         | 17544 ure                      |
| 2001-06-01T00:00:00.000Z | 1 jaar      | oor 1 jaar         | 12408 ure                      |
| 2001-02-01T00:00:00.000Z | 1 jaar      | oor 1 jaar         | 9528 ure                       |
| 2001-01-01T00:00:00.000Z | 1 jaar      | oor 1 jaar         | 8784 ure                       |
| 2000-06-01T00:00:00.000Z | 5 maande    | oor 5 maande       | 3648 ure                       |
| 2000-03-01T00:00:00.000Z | 2 maande    | oor 2 maande       | 1440 ure                       |
| 2000-02-01T00:00:00.000Z | 1 maand     | oor 1 maand        | 744 ure                        |
| 2000-01-15T00:00:00.000Z | 14 dae      | oor 14 dae         | 336 ure                        |
| 2000-01-02T00:00:00.000Z | 1 dag       | oor 1 dag          | 24 ure                         |
| 2000-01-01T06:00:00.000Z | 6 ure       | oor 6 ure          | 6 ure                          |
| 2000-01-01T01:00:00.000Z | 1 uur       | oor 1 uur          | 1 uur                          |
| 2000-01-01T00:45:00.000Z | 45 minute   | oor 45 minute      | 1 uur                          |
| 2000-01-01T00:30:00.000Z | 30 minute   | oor 30 minute      | 1 uur                          |
| 2000-01-01T00:15:00.000Z | 15 minute   | oor 15 minute      | 0 ure                          |
| 2000-01-01T00:01:00.000Z | 'n minuut   | oor 'n minuut      | 0 ure                          |
| 2000-01-01T00:00:25.000Z | 25 sekondes | oor 25 sekondes    | 0 ure                          |
| 2000-01-01T00:00:15.000Z | 15 sekondes | oor 15 sekondes    | 0 ure                          |
| 2000-01-01T00:00:05.000Z | 5 sekondes  | oor 5 sekondes     | 0 ure                          |
| 2000-01-01T00:00:00.000Z | 0 sekondes  | 0 sekondes gelede  | 0 ure                          |
| 1999-12-31T23:59:55.000Z | 5 sekondes  | 5 sekondes gelede  | 0 ure                          |
| 1999-12-31T23:59:45.000Z | 15 sekondes | 15 sekondes gelede | 0 ure                          |
| 1999-12-31T23:59:35.000Z | 25 sekondes | 25 sekondes gelede | 0 ure                          |
| 1999-12-31T23:59:00.000Z | 'n minuut   | 'n minuut gelede   | 0 ure                          |
| 1999-12-31T23:45:00.000Z | 15 minute   | 15 minute gelede   | 0 ure                          |
| 1999-12-31T23:30:00.000Z | 30 minute   | 30 minute gelede   | 1 uur                          |
| 1999-12-31T23:15:00.000Z | 45 minute   | 45 minute gelede   | 1 uur                          |
| 1999-12-31T23:00:00.000Z | 1 uur       | 1 uur gelede       | 1 uur                          |
| 1999-12-31T18:00:00.000Z | 6 ure       | 6 ure gelede       | 6 ure                          |
| 1999-12-30T00:00:00.000Z | 2 dae       | 2 dae gelede       | 48 ure                         |
| 1999-12-15T00:00:00.000Z | 17 dae      | 17 dae gelede      | 408 ure                        |
| 1999-12-01T00:00:00.000Z | 1 maand     | 1 maand gelede     | 744 ure                        |
| 1999-11-01T00:00:00.000Z | 2 maande    | 2 maande gelede    | 1464 ure                       |
| 1999-06-01T00:00:00.000Z | 7 maande    | 7 maande gelede    | 5136 ure                       |
| 1999-01-01T00:00:00.000Z | 1 jaar      | 1 jaar gelede      | 8760 ure                       |
| 1998-12-01T00:00:00.000Z | 1 jaar      | 1 jaar gelede      | 9504 ure                       |
| 1998-06-01T00:00:00.000Z | 2 jaar      | 2 jaar gelede      | 13896 ure                      |
| 1998-01-01T00:00:00.000Z | 2 jaar      | 2 jaar gelede      | 17520 ure                      |
| 1997-01-01T00:00:00.000Z | 3 jaar      | 3 jaar gelede      | 26280 ure                      |
| 1996-01-01T00:00:00.000Z | 4 jaar      | 4 jaar gelede      | 35064 ure                      |
| 1995-01-01T00:00:00.000Z | 5 jaar      | 5 jaar gelede      | 43824 ure                      |
| 1994-01-01T00:00:00.000Z | 6 jaar      | 6 jaar gelede      | 52584 ure                      |

## `formatRelative`

If now is January 1st, 2000, 00:00.

| Date                     | Result                   |
| ------------------------ | ------------------------ |
| 2000-01-10T00:00:00.000Z | 2000/01/10               |
| 2000-01-05T00:00:00.000Z | Woensdag om 00:00        |
| 2000-01-02T00:00:00.000Z | môre om 00:00            |
| 2000-01-01T00:00:00.000Z | vandag om 00:00          |
| 1999-12-31T00:00:00.000Z | gister om 00:00          |
| 1999-12-27T00:00:00.000Z | verlede Maandag om 00:00 |
| 1999-12-21T00:00:00.000Z | 1999/12/21               |

## `formatDuration`

| Duration      | Result     |
| ------------- | ---------- |
| {"years":0}   | 0 jaar     |
| {"years":1}   | 1 jaar     |
| {"years":2}   | 2 jaar     |
| {"months":0}  | 0 maande   |
| {"months":1}  | 1 maand    |
| {"months":2}  | 2 maande   |
| {"weeks":0}   | 0 weke     |
| {"weeks":1}   | 1 week     |
| {"weeks":2}   | 2 weke     |
| {"days":0}    | 0 dae      |
| {"days":1}    | 1 dag      |
| {"days":2}    | 2 dae      |
| {"hours":0}   | 0 ure      |
| {"hours":1}   | 1 uur      |
| {"hours":2}   | 2 ure      |
| {"minutes":0} | 0 minute   |
| {"minutes":1} | 'n minuut  |
| {"minutes":2} | 2 minute   |
| {"seconds":0} | 0 sekondes |
| {"seconds":1} | 1 sekonde  |
| {"seconds":2} | 2 sekondes |

### pkgs/core/src/locale/ar-DZ/snapshot.md

# Algerian Arabic (ar-DZ) locale

## `format` and `parse`

| Title                           | Token string | Date                     | `format` result                                   | `parse` result           |
| ------------------------------- | ------------ | ------------------------ | ------------------------------------------------- | ------------------------ |
| Calendar year                   | yo           | 1987-02-11T12:13:14.015Z | 1987                                              | 1987-01-01T00:00:00.000Z |
|                                 |              | 0005-01-01T12:13:14.015Z | 5                                                 | 0005-01-01T00:00:00.000Z |
| Local week-numbering year       | Yo           | 1987-02-11T12:13:14.015Z | 1987                                              | 1986-12-28T00:00:00.000Z |
|                                 |              | 0005-01-01T12:13:14.015Z | 5                                                 | 0004-12-26T00:00:00.000Z |
| Quarter (formatting)            | Qo           | 2019-01-01T12:13:14.015Z | 1                                                 | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-04-01T12:13:14.015Z | 2                                                 | 2019-04-01T00:00:00.000Z |
|                                 | QQQ          | 2019-01-01T12:13:14.015Z | ر1                                                | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-04-01T12:13:14.015Z | ر2                                                | 2019-04-01T00:00:00.000Z |
|                                 | QQQQ         | 2019-01-01T12:13:14.015Z | الربع الأول                                        | Invalid Date             |
|                                 |              | 2019-04-01T12:13:14.015Z | الربع الثاني                                      | Invalid Date             |
|                                 | QQQQQ        | 2019-01-01T12:13:14.015Z | 1                                                 | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-04-01T12:13:14.015Z | 2                                                 | 2019-04-01T00:00:00.000Z |
| Quarter (stand-alone)           | qo           | 2019-01-01T12:13:14.015Z | 1                                                 | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-04-01T12:13:14.015Z | 2                                                 | 2019-04-01T00:00:00.000Z |
|                                 | qqq          | 2019-01-01T12:13:14.015Z | ر1                                                | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-04-01T12:13:14.015Z | ر2                                                | 2019-04-01T00:00:00.000Z |
|                                 | qqqq         | 2019-01-01T12:13:14.015Z | الربع الأول                                        | Invalid Date             |
|                                 |              | 2019-04-01T12:13:14.015Z | الربع الثاني                                      | Invalid Date             |
| Month (formatting)              | Mo           | 2019-01-11T12:13:14.015Z | 1                                                 | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-02-11T12:13:14.015Z | 2                                                 | 2019-02-01T00:00:00.000Z |
|                                 |              | 2019-03-11T12:13:14.015Z | 3                                                 | 2019-03-01T00:00:00.000Z |
|                                 |              | 2019-04-10T12:13:14.015Z | 4                                                 | 2019-04-01T00:00:00.000Z |
|                                 |              | 2019-05-10T12:13:14.015Z | 5                                                 | 2019-05-01T00:00:00.000Z |
|                                 |              | 2019-06-10T12:13:14.015Z | 6                                                 | 2019-06-01T00:00:00.000Z |
|                                 |              | 2019-07-10T12:13:14.015Z | 7                                                 | 2019-07-01T00:00:00.000Z |
|                                 |              | 2019-08-10T12:13:14.015Z | 8                                                 | 2019-08-01T00:00:00.000Z |
|                                 |              | 2019-09-10T12:13:14.015Z | 9                                                 | 2019-09-01T00:00:00.000Z |
|                                 |              | 2019-10-10T12:13:14.015Z | 10                                                | 2019-10-01T00:00:00.000Z |
|                                 |              | 2019-11-10T12:13:14.015Z | 11                                                | 2019-11-01T00:00:00.000Z |
|                                 |              | 2019-12-10T12:13:14.015Z | 12                                                | 2019-12-01T00:00:00.000Z |
|                                 | MMM          | 2019-01-11T12:13:14.015Z | جانـ                                              | Invalid Date             |
|                                 |              | 2019-02-11T12:13:14.015Z | فيفـ                                              | Invalid Date             |
|                                 |              | 2019-03-11T12:13:14.015Z | مارس                                              | Invalid Date             |
|                                 |              | 2019-04-10T12:13:14.015Z | أفريل                                             | Invalid Date             |
|                                 |              | 2019-05-10T12:13:14.015Z | مايـ                                              | Invalid Date             |
|                                 |              | 2019-06-10T12:13:14.015Z | جوانـ                                             | Invalid Date             |
|                                 |              | 2019-07-10T12:13:14.015Z | جويـ                                              | Invalid Date             |
|                                 |              | 2019-08-10T12:13:14.015Z | أوت                                               | 2019-08-01T00:00:00.000Z |
|                                 |              | 2019-09-10T12:13:14.015Z | سبتـ                                              | Invalid Date             |
|                                 |              | 2019-10-10T12:13:14.015Z | أكتـ                                              | Invalid Date             |
|                                 |              | 2019-11-10T12:13:14.015Z | نوفـ                                              | Invalid Date             |
|                                 |              | 2019-12-10T12:13:14.015Z | ديسـ                                              | Invalid Date             |
|                                 | MMMM         | 2019-01-11T12:13:14.015Z | جانفي                                             | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-02-11T12:13:14.015Z | فيفري                                             | 2019-02-01T00:00:00.000Z |
|                                 |              | 2019-03-11T12:13:14.015Z | مارس                                              | 2019-03-01T00:00:00.000Z |
|                                 |              | 2019-04-10T12:13:14.015Z | أفريل                                             | 2019-04-01T00:00:00.000Z |
|                                 |              | 2019-05-10T12:13:14.015Z | ماي                                               | 2019-05-01T00:00:00.000Z |
|                                 |              | 2019-06-10T12:13:14.015Z | جوان                                              | 2019-06-01T00:00:00.000Z |
|                                 |              | 2019-07-10T12:13:14.015Z | جويلية                                            | 2019-07-01T00:00:00.000Z |
|                                 |              | 2019-08-10T12:13:14.015Z | أوت                                               | 2019-08-01T00:00:00.000Z |
|                                 |              | 2019-09-10T12:13:14.015Z | سبتمبر                                            | 2019-09-01T00:00:00.000Z |
|                                 |              | 2019-10-10T12:13:14.015Z | أكتوبر                                            | 2019-10-01T00:00:00.000Z |
|                                 |              | 2019-11-10T12:13:14.015Z | نوفمبر                                            | 2019-11-01T00:00:00.000Z |
|                                 |              | 2019-12-10T12:13:14.015Z | ديسمبر                                            | 2019-12-01T00:00:00.000Z |
|                                 | MMMMM        | 2019-01-11T12:13:14.015Z | ج                                                 | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-02-11T12:13:14.015Z | ف                                                 | 2019-02-01T00:00:00.000Z |
|                                 |              | 2019-03-11T12:13:14.015Z | م                                                 | 2019-03-01T00:00:00.000Z |
|                                 |              | 2019-04-10T12:13:14.015Z | أ                                                 | 2019-04-01T00:00:00.000Z |
|                                 |              | 2019-05-10T12:13:14.015Z | م                                                 | 2019-03-01T00:00:00.000Z |
|                                 |              | 2019-06-10T12:13:14.015Z | ج                                                 | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-07-10T12:13:14.015Z | ج                                                 | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-08-10T12:13:14.015Z | أ                                                 | 2019-04-01T00:00:00.000Z |
|                                 |              | 2019-09-10T12:13:14.015Z | س                                                 | 2019-09-01T00:00:00.000Z |
|                                 |              | 2019-10-10T12:13:14.015Z | أ                                                 | 2019-04-01T00:00:00.000Z |
|                                 |              | 2019-11-10T12:13:14.015Z | ن                                                 | 2019-11-01T00:00:00.000Z |
|                                 |              | 2019-12-10T12:13:14.015Z | د                                                 | 2019-12-01T00:00:00.000Z |
| Month (stand-alone)             | Lo           | 2019-01-11T12:13:14.015Z | 1                                                 | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-02-11T12:13:14.015Z | 2                                                 | 2019-02-01T00:00:00.000Z |
|                                 |              | 2019-03-11T12:13:14.015Z | 3                                                 | 2019-03-01T00:00:00.000Z |
|                                 |              | 2019-04-10T12:13:14.015Z | 4                                                 | 2019-04-01T00:00:00.000Z |
|                                 |              | 2019-05-10T12:13:14.015Z | 5                                                 | 2019-05-01T00:00:00.000Z |
|                                 |              | 2019-06-10T12:13:14.015Z | 6                                                 | 2019-06-01T00:00:00.000Z |
|                                 |              | 2019-07-10T12:13:14.015Z | 7                                                 | 2019-07-01T00:00:00.000Z |
|                                 |              | 2019-08-10T12:13:14.015Z | 8                                                 | 2019-08-01T00:00:00.000Z |
|                                 |              | 2019-09-10T12:13:14.015Z | 9                                                 | 2019-09-01T00:00:00.000Z |
|                                 |              | 2019-10-10T12:13:14.015Z | 10                                                | 2019-10-01T00:00:00.000Z |
|                                 |              | 2019-11-10T12:13:14.015Z | 11                                                | 2019-11-01T00:00:00.000Z |
|                                 |              | 2019-12-10T12:13:14.015Z | 12                                                | 2019-12-01T00:00:00.000Z |
|                                 | LLL          | 2019-01-11T12:13:14.015Z | جانـ                                              | Invalid Date             |
|                                 |              | 2019-02-11T12:13:14.015Z | فيفـ                                              | Invalid Date             |
|                                 |              | 2019-03-11T12:13:14.015Z | مارس                                              | Invalid Date             |
|                                 |              | 2019-04-10T12:13:14.015Z | أفريل                                             | Invalid Date             |
|                                 |              | 2019-05-10T12:13:14.015Z | مايـ                                              | Invalid Date             |
|                                 |              | 2019-06-10T12:13:14.015Z | جوانـ                                             | Invalid Date             |
|                                 |              | 2019-07-10T12:13:14.015Z | جويـ                                              | Invalid Date             |
|                                 |              | 2019-08-10T12:13:14.015Z | أوت                                               | 2019-08-01T00:00:00.000Z |
|                                 |              | 2019-09-10T12:13:14.015Z | سبتـ                                              | Invalid Date             |
|                                 |              | 2019-10-10T12:13:14.015Z | أكتـ                                              | Invalid Date             |
|                                 |              | 2019-11-10T12:13:14.015Z | نوفـ                                              | Invalid Date             |
|                                 |              | 2019-12-10T12:13:14.015Z | ديسـ                                              | Invalid Date             |
|                                 | LLLL         | 2019-01-11T12:13:14.015Z | جانفي                                             | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-02-11T12:13:14.015Z | فيفري                                             | 2019-02-01T00:00:00.000Z |
|                                 |              | 2019-03-11T12:13:14.015Z | مارس                                              | 2019-03-01T00:00:00.000Z |
|                                 |              | 2019-04-10T12:13:14.015Z | أفريل                                             | 2019-04-01T00:00:00.000Z |
|                                 |              | 2019-05-10T12:13:14.015Z | ماي                                               | 2019-05-01T00:00:00.000Z |
|                                 |              | 2019-06-10T12:13:14.015Z | جوان                                              | 2019-06-01T00:00:00.000Z |
|                                 |              | 2019-07-10T12:13:14.015Z | جويلية                                            | 2019-07-01T00:00:00.000Z |
|                                 |              | 2019-08-10T12:13:14.015Z | أوت                                               | 2019-08-01T00:00:00.000Z |
|                                 |              | 2019-09-10T12:13:14.015Z | سبتمبر                                            | 2019-09-01T00:00:00.000Z |
|                                 |              | 2019-10-10T12:13:14.015Z | أكتوبر                                            | 2019-10-01T00:00:00.000Z |
|                                 |              | 2019-11-10T12:13:14.015Z | نوفمبر                                            | 2019-11-01T00:00:00.000Z |
|                                 |              | 2019-12-10T12:13:14.015Z | ديسمبر                                            | 2019-12-01T00:00:00.000Z |
|                                 | LLLLL        | 2019-01-11T12:13:14.015Z | ج                                                 | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-02-11T12:13:14.015Z | ف                                                 | 2019-02-01T00:00:00.000Z |
|                                 |              | 2019-03-11T12:13:14.015Z | م                                                 | 2019-03-01T00:00:00.000Z |
|                                 |              | 2019-04-10T12:13:14.015Z | أ                                                 | 2019-04-01T00:00:00.000Z |
|                                 |              | 2019-05-10T12:13:14.015Z | م                                                 | 2019-03-01T00:00:00.000Z |
|                                 |              | 2019-06-10T12:13:14.015Z | ج                                                 | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-07-10T12:13:14.015Z | ج                                                 | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-08-10T12:13:14.015Z | أ                                                 | 2019-04-01T00:00:00.000Z |
|                                 |              | 2019-09-10T12:13:14.015Z | س                                                 | 2019-09-01T00:00:00.000Z |
|                                 |              | 2019-10-10T12:13:14.015Z | أ                                                 | 2019-04-01T00:00:00.000Z |
|                                 |              | 2019-11-10T12:13:14.015Z | ن                                                 | 2019-11-01T00:00:00.000Z |
|                                 |              | 2019-12-10T12:13:14.015Z | د                                                 | 2019-12-01T00:00:00.000Z |
| Local week of year              | wo           | 2019-01-01T12:13:14.015Z | 1                                                 | 2018-12-30T00:00:00.000Z |
|                                 |              | 2019-12-01T12:13:14.015Z | 49                                                | 2019-12-01T00:00:00.000Z |
| ISO week of year                | Io           | 2019-01-01T12:13:14.015Z | 1                                                 | 2018-12-31T00:00:00.000Z |
|                                 |              | 2019-12-01T12:13:14.015Z | 48                                                | 2019-11-25T00:00:00.000Z |
| Day of month                    | do           | 2019-02-01T12:13:14.015Z | 1                                                 | 2019-02-01T00:00:00.000Z |
|                                 |              | 2019-02-11T12:13:14.015Z | 11                                                | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-28T12:13:14.015Z | 28                                                | 2019-02-28T00:00:00.000Z |
|                                 | do MMMM      | 2019-02-01T12:13:14.015Z | 1 فيفري                                           | 2019-02-01T00:00:00.000Z |
|                                 |              | 2019-02-11T12:13:14.015Z | 11 فيفري                                          | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-28T12:13:14.015Z | 28 فيفري                                          | 2019-02-28T00:00:00.000Z |
| Day of year                     | Do           | 2019-02-11T12:13:14.015Z | 42                                                | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-12-31T12:13:14.015Z | 365                                               | 2019-12-31T00:00:00.000Z |
| Day of week (formatting)        | E            | 2019-02-11T12:13:14.015Z | اثنـ                                              | Invalid Date             |
|                                 |              | 2019-02-15T12:13:14.015Z | جمعة                                              | 2019-02-15T00:00:00.000Z |
|                                 | EE           | 2019-02-11T12:13:14.015Z | اثنـ                                              | Invalid Date             |
|                                 |              | 2019-02-15T12:13:14.015Z | جمعة                                              | 2019-02-15T00:00:00.000Z |
|                                 | EEE          | 2019-02-11T12:13:14.015Z | اثنـ                                              | Invalid Date             |
|                                 |              | 2019-02-15T12:13:14.015Z | جمعة                                              | 2019-02-15T00:00:00.000Z |
|                                 | EEEE         | 2019-02-11T12:13:14.015Z | الاثنين                                            | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | الجمعة                                            | 2019-02-15T00:00:00.000Z |
|                                 | EEEEE        | 2019-02-11T12:13:14.015Z | ن                                                 | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | ج                                                 | 2019-02-15T00:00:00.000Z |
|                                 | EEEEEE       | 2019-02-11T12:13:14.015Z | اثنين                                             | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | جمعة                                              | 2019-02-15T00:00:00.000Z |
| ISO day of week (formatting)    | io           | 2019-02-11T12:13:14.015Z | 1                                                 | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | 5                                                 | 2019-02-15T00:00:00.000Z |
|                                 | iii          | 2019-02-11T12:13:14.015Z | اثنـ                                              | Invalid Date             |
|                                 |              | 2019-02-15T12:13:14.015Z | جمعة                                              | 2019-02-15T00:00:00.000Z |
|                                 | iiii         | 2019-02-11T12:13:14.015Z | الاثنين                                            | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | الجمعة                                            | 2019-02-15T00:00:00.000Z |
|                                 | iiiii        | 2019-02-11T12:13:14.015Z | ن                                                 | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | ج                                                 | 2019-02-15T00:00:00.000Z |
|                                 | iiiiii       | 2019-02-11T12:13:14.015Z | اثنين                                             | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | جمعة                                              | 2019-02-15T00:00:00.000Z |
| Local day of week (formatting)  | eo           | 2019-02-11T12:13:14.015Z | 2                                                 | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | 6                                                 | 2019-02-15T00:00:00.000Z |
|                                 | eee          | 2019-02-11T12:13:14.015Z | اثنـ                                              | Invalid Date             |
|                                 |              | 2019-02-15T12:13:14.015Z | جمعة                                              | 2019-02-15T00:00:00.000Z |
|                                 | eeee         | 2019-02-11T12:13:14.015Z | الاثنين                                            | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | الجمعة                                            | 2019-02-15T00:00:00.000Z |
|                                 | eeeee        | 2019-02-11T12:13:14.015Z | ن                                                 | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | ج                                                 | 2019-02-15T00:00:00.000Z |
|                                 | eeeeee       | 2019-02-11T12:13:14.015Z | اثنين                                             | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | جمعة                                              | 2019-02-15T00:00:00.000Z |
| Local day of week (stand-alone) | co           | 2019-02-11T12:13:14.015Z | 2                                                 | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | 6                                                 | 2019-02-15T00:00:00.000Z |
|                                 | ccc          | 2019-02-11T12:13:14.015Z | اثنـ                                              | Invalid Date             |
|                                 |              | 2019-02-15T12:13:14.015Z | جمعة                                              | 2019-02-15T00:00:00.000Z |
|                                 | cccc         | 2019-02-11T12:13:14.015Z | الاثنين                                            | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | الجمعة                                            | 2019-02-15T00:00:00.000Z |
|                                 | ccccc        | 2019-02-11T12:13:14.015Z | ن                                                 | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | ج                                                 | 2019-02-15T00:00:00.000Z |
|                                 | cccccc       | 2019-02-11T12:13:14.015Z | اثنين                                             | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | جمعة                                              | 2019-02-15T00:00:00.000Z |
| AM, PM                          | a            | 2019-02-11T11:13:14.015Z | ص                                                 | Invalid Date             |
|                                 |              | 2019-02-11T14:13:14.015Z | م                                                 | Invalid Date             |
|                                 |              | 2019-02-11T19:13:14.015Z | م                                                 | Invalid Date             |
|                                 |              | 2019-02-11T02:13:14.015Z | ص                                                 | Invalid Date             |
|                                 | aa           | 2019-02-11T11:13:14.015Z | ص                                                 | Invalid Date             |
|                                 |              | 2019-02-11T14:13:14.015Z | م                                                 | Invalid Date             |
|                                 |              | 2019-02-11T19:13:14.015Z | م                                                 | Invalid Date             |
|                                 |              | 2019-02-11T02:13:14.015Z | ص                                                 | Invalid Date             |
|                                 | aaa          | 2019-02-11T11:13:14.015Z | ص                                                 | Invalid Date             |
|                                 |              | 2019-02-11T14:13:14.015Z | م                                                 | Invalid Date             |
|                                 |              | 2019-02-11T19:13:14.015Z | م                                                 | Invalid Date             |
|                                 |              | 2019-02-11T02:13:14.015Z | ص                                                 | Invalid Date             |
|                                 | aaaa         | 2019-02-11T11:13:14.015Z | ص                                                 | Invalid Date             |
|                                 |              | 2019-02-11T14:13:14.015Z | م                                                 | Invalid Date             |
|                                 |              | 2019-02-11T19:13:14.015Z | م                                                 | Invalid Date             |
|                                 |              | 2019-02-11T02:13:14.015Z | ص                                                 | Invalid Date             |
|                                 | aaaaa        | 2019-02-11T11:13:14.015Z | ص                                                 | Invalid Date             |
|                                 |              | 2019-02-11T14:13:14.015Z | م                                                 | Invalid Date             |
|                                 |              | 2019-02-11T19:13:14.015Z | م                                                 | Invalid Date             |
|                                 |              | 2019-02-11T02:13:14.015Z | ص                                                 | Invalid Date             |
| AM, PM, noon, midnight          | b            | 2019-02-11T11:13:14.015Z | ص                                                 | Invalid Date             |
|                                 |              | 2019-02-11T14:13:14.015Z | م                                                 | Invalid Date             |
|                                 |              | 2019-02-11T19:13:14.015Z | م                                                 | Invalid Date             |
|                                 |              | 2019-02-11T02:13:14.015Z | ص                                                 | Invalid Date             |
|                                 | bb           | 2019-02-11T11:13:14.015Z | ص                                                 | Invalid Date             |
|                                 |              | 2019-02-11T14:13:14.015Z | م                                                 | Invalid Date             |
|                                 |              | 2019-02-11T19:13:14.015Z | م                                                 | Invalid Date             |
|                                 |              | 2019-02-11T02:13:14.015Z | ص                                                 | Invalid Date             |
|                                 | bbb          | 2019-02-11T11:13:14.015Z | ص                                                 | Invalid Date             |
|                                 |              | 2019-02-11T14:13:14.015Z | م                                                 | Invalid Date             |
|                                 |              | 2019-02-11T19:13:14.015Z | م                                                 | Invalid Date             |
|                                 |              | 2019-02-11T02:13:14.015Z | ص                                                 | Invalid Date             |
|                                 | bbbb         | 2019-02-11T11:13:14.015Z | ص                                                 | Invalid Date             |
|                                 |              | 2019-02-11T14:13:14.015Z | م                                                 | Invalid Date             |
|                                 |              | 2019-02-11T19:13:14.015Z | م                                                 | Invalid Date             |
|                                 |              | 2019-02-11T02:13:14.015Z | ص                                                 | Invalid Date             |
|                                 | bbbbb        | 2019-02-11T11:13:14.015Z | ص                                                 | Invalid Date             |
|                                 |              | 2019-02-11T14:13:14.015Z | م                                                 | Invalid Date             |
|                                 |              | 2019-02-11T19:13:14.015Z | م                                                 | Invalid Date             |
|                                 |              | 2019-02-11T02:13:14.015Z | ص                                                 | Invalid Date             |
| Flexible day period             | B            | 2019-02-11T11:13:14.015Z | في الصباح                                         | Invalid Date             |
|                                 |              | 2019-02-11T14:13:14.015Z | بعد الظهر                                         | Invalid Date             |
|                                 |              | 2019-02-11T19:13:14.015Z | في المساء                                         | Invalid Date             |
|                                 |              | 2019-02-11T02:13:14.015Z | في الليل                                          | Invalid Date             |
|                                 | BB           | 2019-02-11T11:13:14.015Z | في الصباح                                         | Invalid Date             |
|                                 |              | 2019-02-11T14:13:14.015Z | بعد الظهر                                         | Invalid Date             |
|                                 |              | 2019-02-11T19:13:14.015Z | في المساء                                         | Invalid Date             |
|                                 |              | 2019-02-11T02:13:14.015Z | في الليل                                          | Invalid Date             |
|                                 | BBB          | 2019-02-11T11:13:14.015Z | في الصباح                                         | Invalid Date             |
|                                 |              | 2019-02-11T14:13:14.015Z | بعد الظهر                                         | Invalid Date             |
|                                 |              | 2019-02-11T19:13:14.015Z | في المساء                                         | Invalid Date             |
|                                 |              | 2019-02-11T02:13:14.015Z | في الليل                                          | Invalid Date             |
|                                 | BBBB         | 2019-02-11T11:13:14.015Z | صباحاً                                             | Invalid Date             |
|                                 |              | 2019-02-11T14:13:14.015Z | بعد الظـهر                                        | Invalid Date             |
|                                 |              | 2019-02-11T19:13:14.015Z | في المساء                                         | Invalid Date             |
|                                 |              | 2019-02-11T02:13:14.015Z | في الليل                                          | Invalid Date             |
|                                 | BBBBB        | 2019-02-11T11:13:14.015Z | في الصباح                                         | Invalid Date             |
|                                 |              | 2019-02-11T14:13:14.015Z | بعد الظـهر                                        | Invalid Date             |
|                                 |              | 2019-02-11T19:13:14.015Z | في المساء                                         | Invalid Date             |
|                                 |              | 2019-02-11T02:13:14.015Z | في الليل                                          | Invalid Date             |
| Hour [1-12]                     | ho           | 2019-02-11T11:13:14.015Z | 11                                                | 2019-02-11T11:00:00.000Z |
|                                 |              | 2019-02-11T23:13:14.015Z | 11                                                | 2019-02-11T23:00:00.000Z |
| Hour [0-23]                     | Ho           | 2019-02-11T11:13:14.015Z | 11                                                | 2019-02-11T11:00:00.000Z |
|                                 |              | 2019-02-11T23:13:14.015Z | 23                                                | 2019-02-11T23:00:00.000Z |
| Hour [0-11]                     | Ko           | 2019-02-11T11:13:14.015Z | 11                                                | 2019-02-11T11:00:00.000Z |
|                                 |              | 2019-02-11T23:13:14.015Z | 11                                                | 2019-02-11T23:00:00.000Z |
| Hour [1-24]                     | ko           | 2019-02-11T11:13:14.015Z | 11                                                | 2019-02-11T11:00:00.000Z |
|                                 |              | 2019-02-11T23:13:14.015Z | 23                                                | 2019-02-11T23:00:00.000Z |
| Minute                          | mo           | 2019-01-01T12:01:14.015Z | 1                                                 | 2019-01-01T12:01:00.000Z |
|                                 |              | 2019-04-01T12:55:14.015Z | 55                                                | 2019-04-01T12:55:00.000Z |
| Second                          | so           | 2019-01-01T12:13:01.015Z | 1                                                 | 2019-01-01T12:13:01.000Z |
|                                 |              | 2019-04-01T12:13:55.015Z | 55                                                | 2019-04-01T12:13:55.000Z |
| Long localized date             | P            | 1987-01-11T12:13:14.015Z | 01/11/1987                                        | 1987-01-11T00:00:00.000Z |
|                                 |              | 1987-02-11T12:13:14.015Z | 02/11/1987                                        | 1987-02-11T00:00:00.000Z |
|                                 |              | 1987-03-11T12:13:14.015Z | 03/11/1987                                        | 1987-03-11T00:00:00.000Z |
|                                 |              | 1987-04-11T12:13:14.015Z | 04/11/1987                                        | 1987-04-11T00:00:00.000Z |
|                                 |              | 1453-05-29T23:59:59.999Z | 05/29/1453                                        | 1453-05-29T00:00:00.000Z |
|                                 |              | 1987-06-11T12:13:14.015Z | 06/11/1987                                        | 1987-06-11T00:00:00.000Z |
|                                 |              | 1987-07-11T12:13:14.015Z | 07/11/1987                                        | 1987-07-11T00:00:00.000Z |
|                                 |              | 1987-08-11T12:13:14.015Z | 08/11/1987                                        | 1987-08-11T00:00:00.000Z |
|                                 |              | 1987-09-11T12:13:14.015Z | 09/11/1987                                        | 1987-09-11T00:00:00.000Z |
|                                 |              | 1987-10-11T12:13:14.015Z | 10/11/1987                                        | 1987-10-11T00:00:00.000Z |
|                                 |              | 1987-11-11T12:13:14.015Z | 11/11/1987                                        | 1987-11-11T00:00:00.000Z |
|                                 |              | 1987-12-11T12:13:14.015Z | 12/11/1987                                        | 1987-12-11T00:00:00.000Z |
|                                 | PP           | 1987-01-11T12:13:14.015Z | جانـ 11, 1987                                     | Invalid Date             |
|                                 |              | 1987-02-11T12:13:14.015Z | فيفـ 11, 1987                                     | Invalid Date             |
|                                 |              | 1987-03-11T12:13:14.015Z | مارس 11, 1987                                     | Invalid Date             |
|                                 |              | 1987-04-11T12:13:14.015Z | أفريل 11, 1987                                    | Invalid Date             |
|                                 |              | 1453-05-29T23:59:59.999Z | مايـ 29, 1453                                     | Invalid Date             |
|                                 |              | 1987-06-11T12:13:14.015Z | جوانـ 11, 1987                                    | Invalid Date             |
|                                 |              | 1987-07-11T12:13:14.015Z | جويـ 11, 1987                                     | Invalid Date             |
|                                 |              | 1987-08-11T12:13:14.015Z | أوت 11, 1987                                      | 1987-08-11T00:00:00.000Z |
|                                 |              | 1987-09-11T12:13:14.015Z | سبتـ 11, 1987                                     | Invalid Date             |
|                                 |              | 1987-10-11T12:13:14.015Z | أكتـ 11, 1987                                     | Invalid Date             |
|                                 |              | 1987-11-11T12:13:14.015Z | نوفـ 11, 1987                                     | Invalid Date             |
|                                 |              | 1987-12-11T12:13:14.015Z | ديسـ 11, 1987                                     | Invalid Date             |
|                                 | PPP          | 1987-01-11T12:13:14.015Z | جانفي 11, 1987                                    | 1987-01-11T00:00:00.000Z |
|                                 |              | 1987-02-11T12:13:14.015Z | فيفري 11, 1987                                    | 1987-02-11T00:00:00.000Z |
|                                 |              | 1987-03-11T12:13:14.015Z | مارس 11, 1987                                     | 1987-03-11T00:00:00.000Z |
|                                 |              | 1987-04-11T12:13:14.015Z | أفريل 11, 1987                                    | 1987-04-11T00:00:00.000Z |
|                                 |              | 1453-05-29T23:59:59.999Z | ماي 29, 1453                                      | 1453-05-29T00:00:00.000Z |
|                                 |              | 1987-06-11T12:13:14.015Z | جوان 11, 1987                                     | 1987-06-11T00:00:00.000Z |
|                                 |              | 1987-07-11T12:13:14.015Z | جويلية 11, 1987                                   | 1987-07-11T00:00:00.000Z |
|                                 |              | 1987-08-11T12:13:14.015Z | أوت 11, 1987                                      | 1987-08-11T00:00:00.000Z |
|                                 |              | 1987-09-11T12:13:14.015Z | سبتمبر 11, 1987                                   | 1987-09-11T00:00:00.000Z |
|                                 |              | 1987-10-11T12:13:14.015Z | أكتوبر 11, 1987                                   | 1987-10-11T00:00:00.000Z |
|                                 |              | 1987-11-11T12:13:14.015Z | نوفمبر 11, 1987                                   | 1987-11-11T00:00:00.000Z |
|                                 |              | 1987-12-11T12:13:14.015Z | ديسمبر 11, 1987                                   | 1987-12-11T00:00:00.000Z |
|                                 | PPPP         | 1987-01-11T12:13:14.015Z | الأحد, جانفي 11, 1987                              | 1987-01-11T00:00:00.000Z |
|                                 |              | 1987-02-11T12:13:14.015Z | الأربعاء, فيفري 11, 1987                           | 1987-02-11T00:00:00.000Z |
|                                 |              | 1987-03-11T12:13:14.015Z | الأربعاء, مارس 11, 1987                            | 1987-03-11T00:00:00.000Z |
|                                 |              | 1987-04-11T12:13:14.015Z | السبت, أفريل 11, 1987                             | 1987-04-11T00:00:00.000Z |
|                                 |              | 1453-05-29T23:59:59.999Z | الأحد, ماي 29, 1453                                | 1453-05-29T00:00:00.000Z |
|                                 |              | 1987-06-11T12:13:14.015Z | الخميس, جوان 11, 1987                             | 1987-06-11T00:00:00.000Z |
|                                 |              | 1987-07-11T12:13:14.015Z | السبت, جويلية 11, 1987                            | 1987-07-11T00:00:00.000Z |
|                                 |              | 1987-08-11T12:13:14.015Z | الثلاثاء, أوت 11, 1987                             | 1987-08-11T00:00:00.000Z |
|                                 |              | 1987-09-11T12:13:14.015Z | الجمعة, سبتمبر 11, 1987                           | 1987-09-11T00:00:00.000Z |
|                                 |              | 1987-10-11T12:13:14.015Z | الأحد, أكتوبر 11, 1987                             | 1987-10-11T00:00:00.000Z |
|                                 |              | 1987-11-11T12:13:14.015Z | الأربعاء, نوفمبر 11, 1987                          | 1987-11-11T00:00:00.000Z |
|                                 |              | 1987-12-11T12:13:14.015Z | الجمعة, ديسمبر 11, 1987                           | 1987-12-11T00:00:00.000Z |
| Long localized time             | p            | 1987-01-11T12:13:14.015Z | 12:13 م                                           | Invalid Date             |
|                                 |              | 1987-02-11T12:13:14.015Z | 12:13 م                                           | Invalid Date             |
|                                 |              | 1987-03-11T12:13:14.015Z | 12:13 م                                           | Invalid Date             |
|                                 |              | 1987-04-11T12:13:14.015Z | 12:13 م                                           | Invalid Date             |
|                                 |              | 1453-05-29T23:59:59.999Z | 11:59 م                                           | Invalid Date             |
|                                 |              | 1987-06-11T12:13:14.015Z | 12:13 م                                           | Invalid Date             |
|                                 |              | 1987-07-11T12:13:14.015Z | 12:13 م                                           | Invalid Date             |
|                                 |              | 1987-08-11T12:13:14.015Z | 12:13 م                                           | Invalid Date             |
|                                 |              | 1987-09-11T12:13:14.015Z | 12:13 م                                           | Invalid Date             |
|                                 |              | 1987-10-11T12:13:14.015Z | 12:13 م                                           | Invalid Date             |
|                                 |              | 1987-11-11T12:13:14.015Z | 12:13 م                                           | Invalid Date             |
|                                 |              | 1987-12-11T12:13:14.015Z | 12:13 م                                           | Invalid Date             |
|                                 | pp           | 1987-01-11T12:13:14.015Z | 12:13:14 م                                        | Invalid Date             |
|                                 |              | 1987-02-11T12:13:14.015Z | 12:13:14 م                                        | Invalid Date             |
|                                 |              | 1987-03-11T12:13:14.015Z | 12:13:14 م                                        | Invalid Date             |
|                                 |              | 1987-04-11T12:13:14.015Z | 12:13:14 م                                        | Invalid Date             |
|                                 |              | 1453-05-29T23:59:59.999Z | 11:59:59 م                                        | Invalid Date             |
|                                 |              | 1987-06-11T12:13:14.015Z | 12:13:14 م                                        | Invalid Date             |
|                                 |              | 1987-07-11T12:13:14.015Z | 12:13:14 م                                        | Invalid Date             |
|                                 |              | 1987-08-11T12:13:14.015Z | 12:13:14 م                                        | Invalid Date             |
|                                 |              | 1987-09-11T12:13:14.015Z | 12:13:14 م                                        | Invalid Date             |
|                                 |              | 1987-10-11T12:13:14.015Z | 12:13:14 م                                        | Invalid Date             |
|                                 |              | 1987-11-11T12:13:14.015Z | 12:13:14 م                                        | Invalid Date             |
|                                 |              | 1987-12-11T12:13:14.015Z | 12:13:14 م                                        | Invalid Date             |
|                                 | ppp          | 1987-01-11T12:13:14.015Z | 12:13:14 م GMT+0                                  | Invalid Date             |
|                                 |              | 1987-02-11T12:13:14.015Z | 12:13:14 م GMT+0                                  | Invalid Date             |
|                                 |              | 1987-03-11T12:13:14.015Z | 12:13:14 م GMT+0                                  | Invalid Date             |
|                                 |              | 1987-04-11T12:13:14.015Z | 12:13:14 م GMT+0                                  | Invalid Date             |
|                                 |              | 1453-05-29T23:59:59.999Z | 11:59:59 م GMT+0                                  | Invalid Date             |
|                                 |              | 1987-06-11T12:13:14.015Z | 12:13:14 م GMT+0                                  | Invalid Date             |
|                                 |              | 1987-07-11T12:13:14.015Z | 12:13:14 م GMT+0                                  | Invalid Date             |
|                                 |              | 1987-08-11T12:13:14.015Z | 12:13:14 م GMT+0                                  | Invalid Date             |
|                                 |              | 1987-09-11T12:13:14.015Z | 12:13:14 م GMT+0                                  | Invalid Date             |
|                                 |              | 1987-10-11T12:13:14.015Z | 12:13:14 م GMT+0                                  | Invalid Date             |
|                                 |              | 1987-11-11T12:13:14.015Z | 12:13:14 م GMT+0                                  | Invalid Date             |
|                                 |              | 1987-12-11T12:13:14.015Z | 12:13:14 م GMT+0                                  | Invalid Date             |
|                                 | pppp         | 1987-01-11T12:13:14.015Z | 12:13:14 م GMT+00:00                              | Invalid Date             |
|                                 |              | 1987-02-11T12:13:14.015Z | 12:13:14 م GMT+00:00                              | Invalid Date             |
|                                 |              | 1987-03-11T12:13:14.015Z | 12:13:14 م GMT+00:00                              | Invalid Date             |
|                                 |              | 1987-04-11T12:13:14.015Z | 12:13:14 م GMT+00:00                              | Invalid Date             |
|                                 |              | 1453-05-29T23:59:59.999Z | 11:59:59 م GMT+00:00                              | Invalid Date             |
|                                 |              | 1987-06-11T12:13:14.015Z | 12:13:14 م GMT+00:00                              | Invalid Date             |
|                                 |              | 1987-07-11T12:13:14.015Z | 12:13:14 م GMT+00:00                              | Invalid Date             |
|                                 |              | 1987-08-11T12:13:14.015Z | 12:13:14 م GMT+00:00                              | Invalid Date             |
|                                 |              | 1987-09-11T12:13:14.015Z | 12:13:14 م GMT+00:00                              | Invalid Date             |
|                                 |              | 1987-10-11T12:13:14.015Z | 12:13:14 م GMT+00:00                              | Invalid Date             |
|                                 |              | 1987-11-11T12:13:14.015Z | 12:13:14 م GMT+00:00                              | Invalid Date             |
|                                 |              | 1987-12-11T12:13:14.015Z | 12:13:14 م GMT+00:00                              | Invalid Date             |
| Combination of date and time    | Pp           | 1987-01-11T12:13:14.015Z | 01/11/1987, 12:13 م                               | Invalid Date             |
|                                 |              | 1987-02-11T12:13:14.015Z | 02/11/1987, 12:13 م                               | Invalid Date             |
|                                 |              | 1987-03-11T12:13:14.015Z | 03/11/1987, 12:13 م                               | Invalid Date             |
|                                 |              | 1987-04-11T12:13:14.015Z | 04/11/1987, 12:13 م                               | Invalid Date             |
|                                 |              | 1453-05-29T23:59:59.999Z | 05/29/1453, 11:59 م                               | Invalid Date             |
|                                 |              | 1987-06-11T12:13:14.015Z | 06/11/1987, 12:13 م                               | Invalid Date             |
|                                 |              | 1987-07-11T12:13:14.015Z | 07/11/1987, 12:13 م                               | Invalid Date             |
|                                 |              | 1987-08-11T12:13:14.015Z | 08/11/1987, 12:13 م                               | Invalid Date             |
|                                 |              | 1987-09-11T12:13:14.015Z | 09/11/1987, 12:13 م                               | Invalid Date             |
|                                 |              | 1987-10-11T12:13:14.015Z | 10/11/1987, 12:13 م                               | Invalid Date             |
|                                 |              | 1987-11-11T12:13:14.015Z | 11/11/1987, 12:13 م                               | Invalid Date             |
|                                 |              | 1987-12-11T12:13:14.015Z | 12/11/1987, 12:13 م                               | Invalid Date             |
|                                 | PPpp         | 1987-01-11T12:13:14.015Z | جانـ 11, 1987, 12:13:14 م                         | Invalid Date             |
|                                 |              | 1987-02-11T12:13:14.015Z | فيفـ 11, 1987, 12:13:14 م                         | Invalid Date             |
|                                 |              | 1987-03-11T12:13:14.015Z | مارس 11, 1987, 12:13:14 م                         | Invalid Date             |
|                                 |              | 1987-04-11T12:13:14.015Z | أفريل 11, 1987, 12:13:14 م                        | Invalid Date             |
|                                 |              | 1453-05-29T23:59:59.999Z | مايـ 29, 1453, 11:59:59 م                         | Invalid Date             |
|                                 |              | 1987-06-11T12:13:14.015Z | جوانـ 11, 1987, 12:13:14 م                        | Invalid Date             |
|                                 |              | 1987-07-11T12:13:14.015Z | جويـ 11, 1987, 12:13:14 م                         | Invalid Date             |
|                                 |              | 1987-08-11T12:13:14.015Z | أوت 11, 1987, 12:13:14 م                          | Invalid Date             |
|                                 |              | 1987-09-11T12:13:14.015Z | سبتـ 11, 1987, 12:13:14 م                         | Invalid Date             |
|                                 |              | 1987-10-11T12:13:14.015Z | أكتـ 11, 1987, 12:13:14 م                         | Invalid Date             |
|                                 |              | 1987-11-11T12:13:14.015Z | نوفـ 11, 1987, 12:13:14 م                         | Invalid Date             |
|                                 |              | 1987-12-11T12:13:14.015Z | ديسـ 11, 1987, 12:13:14 م                         | Invalid Date             |
|                                 | PPPppp       | 1987-01-11T12:13:14.015Z | جانفي 11, 1987 عند 12:13:14 م GMT+0               | Invalid Date             |
|                                 |              | 1987-02-11T12:13:14.015Z | فيفري 11, 1987 عند 12:13:14 م GMT+0               | Invalid Date             |
|                                 |              | 1987-03-11T12:13:14.015Z | مارس 11, 1987 عند 12:13:14 م GMT+0                | Invalid Date             |
|                                 |              | 1987-04-11T12:13:14.015Z | أفريل 11, 1987 عند 12:13:14 م GMT+0               | Invalid Date             |
|                                 |              | 1453-05-29T23:59:59.999Z | ماي 29, 1453 عند 11:59:59 م GMT+0                 | Invalid Date             |
|                                 |              | 1987-06-11T12:13:14.015Z | جوان 11, 1987 عند 12:13:14 م GMT+0                | Invalid Date             |
|                                 |              | 1987-07-11T12:13:14.015Z | جويلية 11, 1987 عند 12:13:14 م GMT+0              | Invalid Date             |
|                                 |              | 1987-08-11T12:13:14.015Z | أوت 11, 1987 عند 12:13:14 م GMT+0                 | Invalid Date             |
|                                 |              | 1987-09-11T12:13:14.015Z | سبتمبر 11, 1987 عند 12:13:14 م GMT+0              | Invalid Date             |
|                                 |              | 1987-10-11T12:13:14.015Z | أكتوبر 11, 1987 عند 12:13:14 م GMT+0              | Invalid Date             |
|                                 |              | 1987-11-11T12:13:14.015Z | نوفمبر 11, 1987 عند 12:13:14 م GMT+0              | Invalid Date             |
|                                 |              | 1987-12-11T12:13:14.015Z | ديسمبر 11, 1987 عند 12:13:14 م GMT+0              | Invalid Date             |
|                                 | PPPPpppp     | 1987-01-11T12:13:14.015Z | الأحد, جانفي 11, 1987 عند 12:13:14 م GMT+00:00     | Invalid Date             |
|                                 |              | 1987-02-11T12:13:14.015Z | الأربعاء, فيفري 11, 1987 عند 12:13:14 م GMT+00:00  | Invalid Date             |
|                                 |              | 1987-03-11T12:13:14.015Z | الأربعاء, مارس 11, 1987 عند 12:13:14 م GMT+00:00   | Invalid Date             |
|                                 |              | 1987-04-11T12:13:14.015Z | السبت, أفريل 11, 1987 عند 12:13:14 م GMT+00:00    | Invalid Date             |
|                                 |              | 1453-05-29T23:59:59.999Z | الأحد, ماي 29, 1453 عند 11:59:59 م GMT+00:00       | Invalid Date             |
|                                 |              | 1987-06-11T12:13:14.015Z | الخميس, جوان 11, 1987 عند 12:13:14 م GMT+00:00    | Invalid Date             |
|                                 |              | 1987-07-11T12:13:14.015Z | السبت, جويلية 11, 1987 عند 12:13:14 م GMT+00:00   | Invalid Date             |
|                                 |              | 1987-08-11T12:13:14.015Z | الثلاثاء, أوت 11, 1987 عند 12:13:14 م GMT+00:00    | Invalid Date             |
|                                 |              | 1987-09-11T12:13:14.015Z | الجمعة, سبتمبر 11, 1987 عند 12:13:14 م GMT+00:00  | Invalid Date             |
|                                 |              | 1987-10-11T12:13:14.015Z | الأحد, أكتوبر 11, 1987 عند 12:13:14 م GMT+00:00    | Invalid Date             |
|                                 |              | 1987-11-11T12:13:14.015Z | الأربعاء, نوفمبر 11, 1987 عند 12:13:14 م GMT+00:00 | Invalid Date             |
|                                 |              | 1987-12-11T12:13:14.015Z | الجمعة, ديسمبر 11, 1987 عند 12:13:14 م GMT+00:00  | Invalid Date             |

## `formatDistance`

If now is January 1st, 2000, 00:00.

| Date                     | Result            | `includeSeconds: true` | `addSuffix: true`        |
| ------------------------ | ----------------- | ---------------------- | ------------------------ |
| 2006-01-01T00:00:00.000Z | 6 أعوام تقريباً    | 6 أعوام تقريباً         | في خلال 6 أعوام تقريباً    |
| 2005-01-01T00:00:00.000Z | 5 أعوام تقريباً    | 5 أعوام تقريباً         | في خلال 5 أعوام تقريباً    |
| 2004-01-01T00:00:00.000Z | 4 أعوام تقريباً    | 4 أعوام تقريباً         | في خلال 4 أعوام تقريباً    |
| 2003-01-01T00:00:00.000Z | 3 أعوام تقريباً    | 3 أعوام تقريباً         | في خلال 3 أعوام تقريباً    |
| 2002-01-01T00:00:00.000Z | عامين تقريباً      | عامين تقريباً           | في خلال عامين تقريباً      |
| 2001-06-01T00:00:00.000Z | أكثر من عام       | أكثر من عام            | في خلال أكثر من عام       |
| 2001-02-01T00:00:00.000Z | عام واحد تقريباً   | عام واحد تقريباً        | في خلال عام واحد تقريباً   |
| 2001-01-01T00:00:00.000Z | عام واحد تقريباً   | عام واحد تقريباً        | في خلال عام واحد تقريباً   |
| 2000-06-01T00:00:00.000Z | 5 أشهر            | 5 أشهر                 | في خلال 5 أشهر            |
| 2000-03-01T00:00:00.000Z | شهرين             | شهرين                  | في خلال شهرين             |
| 2000-02-01T00:00:00.000Z | شهر واحد تقريباً   | شهر واحد تقريباً        | في خلال شهر واحد تقريباً   |
| 2000-01-15T00:00:00.000Z | 14 يوم            | 14 يوم                 | في خلال 14 يوم            |
| 2000-01-02T00:00:00.000Z | يوم واحد          | يوم واحد               | في خلال يوم واحد          |
| 2000-01-01T06:00:00.000Z | 6 ساعات تقريباً    | 6 ساعات تقريباً         | في خلال 6 ساعات تقريباً    |
| 2000-01-01T01:00:00.000Z | ساعة واحدة تقريباً | ساعة واحدة تقريباً      | في خلال ساعة واحدة تقريباً |
| 2000-01-01T00:45:00.000Z | ساعة واحدة تقريباً | ساعة واحدة تقريباً      | في خلال ساعة واحدة تقريباً |
| 2000-01-01T00:30:00.000Z | 30 دقيقة          | 30 دقيقة               | في خلال 30 دقيقة          |
| 2000-01-01T00:15:00.000Z | 15 دقيقة          | 15 دقيقة               | في خلال 15 دقيقة          |
| 2000-01-01T00:01:00.000Z | دقيقة واحدة       | دقيقة واحدة            | في خلال دقيقة واحدة       |
| 2000-01-01T00:00:25.000Z | أقل من دقيقة      | نصف دقيقة              | في خلال أقل من دقيقة      |
| 2000-01-01T00:00:15.000Z | أقل من دقيقة      | أقل من 20 ثانية        | في خلال أقل من دقيقة      |
| 2000-01-01T00:00:05.000Z | أقل من دقيقة      | أقل من 10 ثواني        | في خلال أقل من دقيقة      |
| 2000-01-01T00:00:00.000Z | أقل من دقيقة      | أقل من 5 ثواني         | منذ أقل من دقيقة         |
| 1999-12-31T23:59:55.000Z | أقل من دقيقة      | أقل من 10 ثواني        | منذ أقل من دقيقة         |
| 1999-12-31T23:59:45.000Z | أقل من دقيقة      | أقل من 20 ثانية        | منذ أقل من دقيقة         |
| 1999-12-31T23:59:35.000Z | أقل من دقيقة      | نصف دقيقة              | منذ أقل من دقيقة         |
| 1999-12-31T23:59:00.000Z | دقيقة واحدة       | دقيقة واحدة            | منذ دقيقة واحدة          |
| 1999-12-31T23:45:00.000Z | 15 دقيقة          | 15 دقيقة               | منذ 15 دقيقة             |
| 1999-12-31T23:30:00.000Z | 30 دقيقة          | 30 دقيقة               | منذ 30 دقيقة             |
| 1999-12-31T23:15:00.000Z | ساعة واحدة تقريباً | ساعة واحدة تقريباً      | منذ ساعة واحدة تقريباً    |
| 1999-12-31T23:00:00.000Z | ساعة واحدة تقريباً | ساعة واحدة تقريباً      | منذ ساعة واحدة تقريباً    |
| 1999-12-31T18:00:00.000Z | 6 ساعات تقريباً    | 6 ساعات تقريباً         | منذ 6 ساعات تقريباً       |
| 1999-12-30T00:00:00.000Z | يومين             | يومين                  | منذ يومين                |
| 1999-12-15T00:00:00.000Z | 17 يوم            | 17 يوم                 | منذ 17 يوم               |
| 1999-12-01T00:00:00.000Z | شهر واحد تقريباً   | شهر واحد تقريباً        | منذ شهر واحد تقريباً      |
| 1999-11-01T00:00:00.000Z | شهرين             | شهرين                  | منذ شهرين                |
| 1999-06-01T00:00:00.000Z | 7 أشهر            | 7 أشهر                 | منذ 7 أشهر               |
| 1999-01-01T00:00:00.000Z | عام واحد تقريباً   | عام واحد تقريباً        | منذ عام واحد تقريباً      |
| 1998-12-01T00:00:00.000Z | عام واحد تقريباً   | عام واحد تقريباً        | منذ عام واحد تقريباً      |
| 1998-06-01T00:00:00.000Z | أكثر من عام       | أكثر من عام            | منذ أكثر من عام          |
| 1998-01-01T00:00:00.000Z | عامين تقريباً      | عامين تقريباً           | منذ عامين تقريباً         |
| 1997-01-01T00:00:00.000Z | 3 أعوام تقريباً    | 3 أعوام تقريباً         | منذ 3 أعوام تقريباً       |
| 1996-01-01T00:00:00.000Z | 4 أعوام تقريباً    | 4 أعوام تقريباً         | منذ 4 أعوام تقريباً       |
| 1995-01-01T00:00:00.000Z | 5 أعوام تقريباً    | 5 أعوام تقريباً         | منذ 5 أعوام تقريباً       |
| 1994-01-01T00:00:00.000Z | 6 أعوام تقريباً    | 6 أعوام تقريباً         | منذ 6 أعوام تقريباً       |

## `formatDistanceStrict`

If now is January 1st, 2000, 00:00.

| Date                     | Result      | `addSuffix: true`  | With forced unit (i.e. `hour`) |
| ------------------------ | ----------- | ------------------ | ------------------------------ |
| 2006-01-01T00:00:00.000Z | 6 أعوام     | في خلال 6 أعوام     | 52608 ساعة                     |
| 2005-01-01T00:00:00.000Z | 5 أعوام     | في خلال 5 أعوام     | 43848 ساعة                     |
| 2004-01-01T00:00:00.000Z | 4 أعوام     | في خلال 4 أعوام     | 35064 ساعة                     |
| 2003-01-01T00:00:00.000Z | 3 أعوام     | في خلال 3 أعوام     | 26304 ساعة                     |
| 2002-01-01T00:00:00.000Z | عامين       | في خلال عامين       | 17544 ساعة                     |
| 2001-06-01T00:00:00.000Z | عام واحد    | في خلال عام واحد    | 12408 ساعة                     |
| 2001-02-01T00:00:00.000Z | عام واحد    | في خلال عام واحد    | 9528 ساعة                      |
| 2001-01-01T00:00:00.000Z | عام واحد    | في خلال عام واحد    | 8784 ساعة                      |
| 2000-06-01T00:00:00.000Z | 5 أشهر      | في خلال 5 أشهر      | 3648 ساعة                      |
| 2000-03-01T00:00:00.000Z | شهرين       | في خلال شهرين       | 1440 ساعة                      |
| 2000-02-01T00:00:00.000Z | شهر واحد    | في خلال شهر واحد    | 744 ساعة                       |
| 2000-01-15T00:00:00.000Z | 14 يوم      | في خلال 14 يوم      | 336 ساعة                       |
| 2000-01-02T00:00:00.000Z | يوم واحد    | في خلال يوم واحد    | 24 ساعة                        |
| 2000-01-01T06:00:00.000Z | 6 ساعات     | في خلال 6 ساعات     | 6 ساعات                        |
| 2000-01-01T01:00:00.000Z | ساعة واحدة  | في خلال ساعة واحدة  | ساعة واحدة                     |
| 2000-01-01T00:45:00.000Z | 45 دقيقة    | في خلال 45 دقيقة    | ساعة واحدة                     |
| 2000-01-01T00:30:00.000Z | 30 دقيقة    | في خلال 30 دقيقة    | ساعة واحدة                     |
| 2000-01-01T00:15:00.000Z | 15 دقيقة    | في خلال 15 دقيقة    | 0 ساعات                        |
| 2000-01-01T00:01:00.000Z | دقيقة واحدة | في خلال دقيقة واحدة | 0 ساعات                        |
| 2000-01-01T00:00:25.000Z | 25 ثانية    | في خلال 25 ثانية    | 0 ساعات                        |
| 2000-01-01T00:00:15.000Z | 15 ثانية    | في خلال 15 ثانية    | 0 ساعات                        |
| 2000-01-01T00:00:05.000Z | 5 ثواني     | في خلال 5 ثواني     | 0 ساعات                        |
| 2000-01-01T00:00:00.000Z | 0 ثواني     | منذ 0 ثواني        | 0 ساعات                        |
| 1999-12-31T23:59:55.000Z | 5 ثواني     | منذ 5 ثواني        | 0 ساعات                        |
| 1999-12-31T23:59:45.000Z | 15 ثانية    | منذ 15 ثانية       | 0 ساعات                        |
| 1999-12-31T23:59:35.000Z | 25 ثانية    | منذ 25 ثانية       | 0 ساعات                        |
| 1999-12-31T23:59:00.000Z | دقيقة واحدة | منذ دقيقة واحدة    | 0 ساعات                        |
| 1999-12-31T23:45:00.000Z | 15 دقيقة    | منذ 15 دقيقة       | 0 ساعات                        |
| 1999-12-31T23:30:00.000Z | 30 دقيقة    | منذ 30 دقيقة       | ساعة واحدة                     |
| 1999-12-31T23:15:00.000Z | 45 دقيقة    | منذ 45 دقيقة       | ساعة واحدة                     |
| 1999-12-31T23:00:00.000Z | ساعة واحدة  | منذ ساعة واحدة     | ساعة واحدة                     |
| 1999-12-31T18:00:00.000Z | 6 ساعات     | منذ 6 ساعات        | 6 ساعات                        |
| 1999-12-30T00:00:00.000Z | يومين       | منذ يومين          | 48 ساعة                        |
| 1999-12-15T00:00:00.000Z | 17 يوم      | منذ 17 يوم         | 408 ساعة                       |
| 1999-12-01T00:00:00.000Z | شهر واحد    | منذ شهر واحد       | 744 ساعة                       |
| 1999-11-01T00:00:00.000Z | شهرين       | منذ شهرين          | 1464 ساعة                      |
| 1999-06-01T00:00:00.000Z | 7 أشهر      | منذ 7 أشهر         | 5136 ساعة                      |
| 1999-01-01T00:00:00.000Z | عام واحد    | منذ عام واحد       | 8760 ساعة                      |
| 1998-12-01T00:00:00.000Z | عام واحد    | منذ عام واحد       | 9504 ساعة                      |
| 1998-06-01T00:00:00.000Z | عامين       | منذ عامين          | 13896 ساعة                     |
| 1998-01-01T00:00:00.000Z | عامين       | منذ عامين          | 17520 ساعة                     |
| 1997-01-01T00:00:00.000Z | 3 أعوام     | منذ 3 أعوام        | 26280 ساعة                     |
| 1996-01-01T00:00:00.000Z | 4 أعوام     | منذ 4 أعوام        | 35064 ساعة                     |
| 1995-01-01T00:00:00.000Z | 5 أعوام     | منذ 5 أعوام        | 43824 ساعة                     |
| 1994-01-01T00:00:00.000Z | 6 أعوام     | منذ 6 أعوام        | 52584 ساعة                     |

## `formatRelative`

If now is January 1st, 2000, 00:00.

| Date                     | Result                 |
| ------------------------ | ---------------------- |
| 2000-01-10T00:00:00.000Z | 01/10/2000             |
| 2000-01-05T00:00:00.000Z | الأربعاء عند 12:00 ص    |
| 2000-01-02T00:00:00.000Z | غداً عند 12:00 ص        |
| 2000-01-01T00:00:00.000Z | اليوم عند 12:00 ص      |
| 1999-12-31T00:00:00.000Z | أمس عند 12:00 ص        |
| 1999-12-27T00:00:00.000Z | أخر الاثنين عند 12:00 ص |
| 1999-12-21T00:00:00.000Z | 12/21/1999             |

## `formatDuration`

| Duration      | Result      |
| ------------- | ----------- |
| {"years":0}   | 0 أعوام     |
| {"years":1}   | عام واحد    |
| {"years":2}   | عامين       |
| {"months":0}  | 0 أشهر      |
| {"months":1}  | شهر واحد    |
| {"months":2}  | شهرين       |
| {"weeks":0}   | 0 أسابيع    |
| {"weeks":1}   | أسبوع واحد  |
| {"weeks":2}   | أسبوعين     |
| {"days":0}    | 0 أيام      |
| {"days":1}    | يوم واحد    |
| {"days":2}    | يومين       |
| {"hours":0}   | 0 ساعات     |
| {"hours":1}   | ساعة واحدة  |
| {"hours":2}   | ساعتين      |
| {"minutes":0} | 0 دقائق     |
| {"minutes":1} | دقيقة واحدة |
| {"minutes":2} | دقيقتين     |
| {"seconds":0} | 0 ثواني     |
| {"seconds":1} | ثانية واحدة |
| {"seconds":2} | ثانتين      |

### pkgs/core/src/locale/ar-EG/snapshot.md

# Arabic (ar-EG) locale

## `format` and `parse`

| Title                           | Token string | Date                     | `format` result                                     | `parse` result           |
| ------------------------------- | ------------ | ------------------------ | --------------------------------------------------- | ------------------------ |
| Calendar year                   | yo           | 1987-02-11T12:13:14.015Z | 1987                                                | 1987-01-01T00:00:00.000Z |
|                                 |              | 0005-01-01T12:13:14.015Z | 5                                                   | 0005-01-01T00:00:00.000Z |
| Local week-numbering year       | Yo           | 1987-02-11T12:13:14.015Z | 1987                                                | 1986-12-28T00:00:00.000Z |
|                                 |              | 0005-01-01T12:13:14.015Z | 5                                                   | 0004-12-26T00:00:00.000Z |
| Quarter (formatting)            | Qo           | 2019-01-01T12:13:14.015Z | 1                                                   | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-04-01T12:13:14.015Z | 2                                                   | 2019-04-01T00:00:00.000Z |
|                                 | QQQ          | 2019-01-01T12:13:14.015Z | ر1                                                  | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-04-01T12:13:14.015Z | ر2                                                  | 2019-04-01T00:00:00.000Z |
|                                 | QQQQ         | 2019-01-01T12:13:14.015Z | الربع الأول                                          | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-04-01T12:13:14.015Z | الربع الثاني                                        | 2019-04-01T00:00:00.000Z |
|                                 | QQQQQ        | 2019-01-01T12:13:14.015Z | 1                                                   | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-04-01T12:13:14.015Z | 2                                                   | 2019-04-01T00:00:00.000Z |
| Quarter (stand-alone)           | qo           | 2019-01-01T12:13:14.015Z | 1                                                   | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-04-01T12:13:14.015Z | 2                                                   | 2019-04-01T00:00:00.000Z |
|                                 | qqq          | 2019-01-01T12:13:14.015Z | ر1                                                  | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-04-01T12:13:14.015Z | ر2                                                  | 2019-04-01T00:00:00.000Z |
|                                 | qqqq         | 2019-01-01T12:13:14.015Z | الربع الأول                                          | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-04-01T12:13:14.015Z | الربع الثاني                                        | 2019-04-01T00:00:00.000Z |
| Month (formatting)              | Mo           | 2019-01-11T12:13:14.015Z | 1                                                   | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-02-11T12:13:14.015Z | 2                                                   | 2019-02-01T00:00:00.000Z |
|                                 |              | 2019-03-11T12:13:14.015Z | 3                                                   | 2019-03-01T00:00:00.000Z |
|                                 |              | 2019-04-10T12:13:14.015Z | 4                                                   | 2019-04-01T00:00:00.000Z |
|                                 |              | 2019-05-10T12:13:14.015Z | 5                                                   | 2019-05-01T00:00:00.000Z |
|                                 |              | 2019-06-10T12:13:14.015Z | 6                                                   | 2019-06-01T00:00:00.000Z |
|                                 |              | 2019-07-10T12:13:14.015Z | 7                                                   | 2019-07-01T00:00:00.000Z |
|                                 |              | 2019-08-10T12:13:14.015Z | 8                                                   | 2019-08-01T00:00:00.000Z |
|                                 |              | 2019-09-10T12:13:14.015Z | 9                                                   | 2019-09-01T00:00:00.000Z |
|                                 |              | 2019-10-10T12:13:14.015Z | 10                                                  | 2019-10-01T00:00:00.000Z |
|                                 |              | 2019-11-10T12:13:14.015Z | 11                                                  | 2019-11-01T00:00:00.000Z |
|                                 |              | 2019-12-10T12:13:14.015Z | 12                                                  | 2019-12-01T00:00:00.000Z |
|                                 | MMM          | 2019-01-11T12:13:14.015Z | ينا                                                 | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-02-11T12:13:14.015Z | فبر                                                 | 2019-02-01T00:00:00.000Z |
|                                 |              | 2019-03-11T12:13:14.015Z | مارس                                                | 2019-03-01T00:00:00.000Z |
|                                 |              | 2019-04-10T12:13:14.015Z | أبريل                                               | 2019-04-01T00:00:00.000Z |
|                                 |              | 2019-05-10T12:13:14.015Z | مايو                                                | 2019-05-01T00:00:00.000Z |
|                                 |              | 2019-06-10T12:13:14.015Z | يونـ                                                | 2019-06-01T00:00:00.000Z |
|                                 |              | 2019-07-10T12:13:14.015Z | يولـ                                                | 2019-07-01T00:00:00.000Z |
|                                 |              | 2019-08-10T12:13:14.015Z | أغسـ                                                | 2019-08-01T00:00:00.000Z |
|                                 |              | 2019-09-10T12:13:14.015Z | سبتـ                                                | 2019-09-01T00:00:00.000Z |
|                                 |              | 2019-10-10T12:13:14.015Z | أكتـ                                                | 2019-10-01T00:00:00.000Z |
|                                 |              | 2019-11-10T12:13:14.015Z | نوفـ                                                | 2019-11-01T00:00:00.000Z |
|                                 |              | 2019-12-10T12:13:14.015Z | ديسـ                                                | 2019-12-01T00:00:00.000Z |
|                                 | MMMM         | 2019-01-11T12:13:14.015Z | يناير                                               | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-02-11T12:13:14.015Z | فبراير                                              | 2019-02-01T00:00:00.000Z |
|                                 |              | 2019-03-11T12:13:14.015Z | مارس                                                | 2019-03-01T00:00:00.000Z |
|                                 |              | 2019-04-10T12:13:14.015Z | أبريل                                               | 2019-04-01T00:00:00.000Z |
|                                 |              | 2019-05-10T12:13:14.015Z | مايو                                                | 2019-05-01T00:00:00.000Z |
|                                 |              | 2019-06-10T12:13:14.015Z | يونيو                                               | 2019-06-01T00:00:00.000Z |
|                                 |              | 2019-07-10T12:13:14.015Z | يوليو                                               | 2019-07-01T00:00:00.000Z |
|                                 |              | 2019-08-10T12:13:14.015Z | أغسطس                                               | 2019-08-01T00:00:00.000Z |
|                                 |              | 2019-09-10T12:13:14.015Z | سبتمبر                                              | 2019-09-01T00:00:00.000Z |
|                                 |              | 2019-10-10T12:13:14.015Z | أكتوبر                                              | 2019-10-01T00:00:00.000Z |
|                                 |              | 2019-11-10T12:13:14.015Z | نوفمبر                                              | 2019-11-01T00:00:00.000Z |
|                                 |              | 2019-12-10T12:13:14.015Z | ديسمبر                                              | 2019-12-01T00:00:00.000Z |
|                                 | MMMMM        | 2019-01-11T12:13:14.015Z | ي                                                   | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-02-11T12:13:14.015Z | ف                                                   | 2019-02-01T00:00:00.000Z |
|                                 |              | 2019-03-11T12:13:14.015Z | م                                                   | 2019-03-01T00:00:00.000Z |
|                                 |              | 2019-04-10T12:13:14.015Z | أ                                                   | 2019-04-01T00:00:00.000Z |
|                                 |              | 2019-05-10T12:13:14.015Z | م                                                   | 2019-03-01T00:00:00.000Z |
|                                 |              | 2019-06-10T12:13:14.015Z | ي                                                   | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-07-10T12:13:14.015Z | ي                                                   | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-08-10T12:13:14.015Z | أ                                                   | 2019-04-01T00:00:00.000Z |
|                                 |              | 2019-09-10T12:13:14.015Z | س                                                   | 2019-09-01T00:00:00.000Z |
|                                 |              | 2019-10-10T12:13:14.015Z | أ                                                   | 2019-04-01T00:00:00.000Z |
|                                 |              | 2019-11-10T12:13:14.015Z | ن                                                   | 2019-11-01T00:00:00.000Z |
|                                 |              | 2019-12-10T12:13:14.015Z | د                                                   | 2019-12-01T00:00:00.000Z |
| Month (stand-alone)             | Lo           | 2019-01-11T12:13:14.015Z | 1                                                   | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-02-11T12:13:14.015Z | 2                                                   | 2019-02-01T00:00:00.000Z |
|                                 |              | 2019-03-11T12:13:14.015Z | 3                                                   | 2019-03-01T00:00:00.000Z |
|                                 |              | 2019-04-10T12:13:14.015Z | 4                                                   | 2019-04-01T00:00:00.000Z |
|                                 |              | 2019-05-10T12:13:14.015Z | 5                                                   | 2019-05-01T00:00:00.000Z |
|                                 |              | 2019-06-10T12:13:14.015Z | 6                                                   | 2019-06-01T00:00:00.000Z |
|                                 |              | 2019-07-10T12:13:14.015Z | 7                                                   | 2019-07-01T00:00:00.000Z |
|                                 |              | 2019-08-10T12:13:14.015Z | 8                                                   | 2019-08-01T00:00:00.000Z |
|                                 |              | 2019-09-10T12:13:14.015Z | 9                                                   | 2019-09-01T00:00:00.000Z |
|                                 |              | 2019-10-10T12:13:14.015Z | 10                                                  | 2019-10-01T00:00:00.000Z |
|                                 |              | 2019-11-10T12:13:14.015Z | 11                                                  | 2019-11-01T00:00:00.000Z |
|                                 |              | 2019-12-10T12:13:14.015Z | 12                                                  | 2019-12-01T00:00:00.000Z |
|                                 | LLL          | 2019-01-11T12:13:14.015Z | ينا                                                 | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-02-11T12:13:14.015Z | فبر                                                 | 2019-02-01T00:00:00.000Z |
|                                 |              | 2019-03-11T12:13:14.015Z | مارس                                                | 2019-03-01T00:00:00.000Z |
|                                 |              | 2019-04-10T12:13:14.015Z | أبريل                                               | 2019-04-01T00:00:00.000Z |
|                                 |              | 2019-05-10T12:13:14.015Z | مايو                                                | 2019-05-01T00:00:00.000Z |
|                                 |              | 2019-06-10T12:13:14.015Z | يونـ                                                | 2019-06-01T00:00:00.000Z |
|                                 |              | 2019-07-10T12:13:14.015Z | يولـ                                                | 2019-07-01T00:00:00.000Z |
|                                 |              | 2019-08-10T12:13:14.015Z | أغسـ                                                | 2019-08-01T00:00:00.000Z |
|                                 |              | 2019-09-10T12:13:14.015Z | سبتـ                                                | 2019-09-01T00:00:00.000Z |
|                                 |              | 2019-10-10T12:13:14.015Z | أكتـ                                                | 2019-10-01T00:00:00.000Z |
|                                 |              | 2019-11-10T12:13:14.015Z | نوفـ                                                | 2019-11-01T00:00:00.000Z |
|                                 |              | 2019-12-10T12:13:14.015Z | ديسـ                                                | 2019-12-01T00:00:00.000Z |
|                                 | LLLL         | 2019-01-11T12:13:14.015Z | يناير                                               | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-02-11T12:13:14.015Z | فبراير                                              | 2019-02-01T00:00:00.000Z |
|                                 |              | 2019-03-11T12:13:14.015Z | مارس                                                | 2019-03-01T00:00:00.000Z |
|                                 |              | 2019-04-10T12:13:14.015Z | أبريل                                               | 2019-04-01T00:00:00.000Z |
|                                 |              | 2019-05-10T12:13:14.015Z | مايو                                                | 2019-05-01T00:00:00.000Z |
|                                 |              | 2019-06-10T12:13:14.015Z | يونيو                                               | 2019-06-01T00:00:00.000Z |
|                                 |              | 2019-07-10T12:13:14.015Z | يوليو                                               | 2019-07-01T00:00:00.000Z |
|                                 |              | 2019-08-10T12:13:14.015Z | أغسطس                                               | 2019-08-01T00:00:00.000Z |
|                                 |              | 2019-09-10T12:13:14.015Z | سبتمبر                                              | 2019-09-01T00:00:00.000Z |
|                                 |              | 2019-10-10T12:13:14.015Z | أكتوبر                                              | 2019-10-01T00:00:00.000Z |
|                                 |              | 2019-11-10T12:13:14.015Z | نوفمبر                                              | 2019-11-01T00:00:00.000Z |
|                                 |              | 2019-12-10T12:13:14.015Z | ديسمبر                                              | 2019-12-01T00:00:00.000Z |
|                                 | LLLLL        | 2019-01-11T12:13:14.015Z | ي                                                   | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-02-11T12:13:14.015Z | ف                                                   | 2019-02-01T00:00:00.000Z |
|                                 |              | 2019-03-11T12:13:14.015Z | م                                                   | 2019-03-01T00:00:00.000Z |
|                                 |              | 2019-04-10T12:13:14.015Z | أ                                                   | 2019-04-01T00:00:00.000Z |
|                                 |              | 2019-05-10T12:13:14.015Z | م                                                   | 2019-03-01T00:00:00.000Z |
|                                 |              | 2019-06-10T12:13:14.015Z | ي                                                   | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-07-10T12:13:14.015Z | ي                                                   | 2019-01-01T00:00:00.000Z |
|                                 |              | 2019-08-10T12:13:14.015Z | أ                                                   | 2019-04-01T00:00:00.000Z |
|                                 |              | 2019-09-10T12:13:14.015Z | س                                                   | 2019-09-01T00:00:00.000Z |
|                                 |              | 2019-10-10T12:13:14.015Z | أ                                                   | 2019-04-01T00:00:00.000Z |
|                                 |              | 2019-11-10T12:13:14.015Z | ن                                                   | 2019-11-01T00:00:00.000Z |
|                                 |              | 2019-12-10T12:13:14.015Z | د                                                   | 2019-12-01T00:00:00.000Z |
| Local week of year              | wo           | 2019-01-01T12:13:14.015Z | 1                                                   | 2018-12-30T00:00:00.000Z |
|                                 |              | 2019-12-01T12:13:14.015Z | 49                                                  | 2019-12-01T00:00:00.000Z |
| ISO week of year                | Io           | 2019-01-01T12:13:14.015Z | 1                                                   | 2018-12-31T00:00:00.000Z |
|                                 |              | 2019-12-01T12:13:14.015Z | 48                                                  | 2019-11-25T00:00:00.000Z |
| Day of month                    | do           | 2019-02-01T12:13:14.015Z | 1                                                   | 2019-02-01T00:00:00.000Z |
|                                 |              | 2019-02-11T12:13:14.015Z | 11                                                  | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-28T12:13:14.015Z | 28                                                  | 2019-02-28T00:00:00.000Z |
|                                 | do MMMM      | 2019-02-01T12:13:14.015Z | 1 فبراير                                            | 2019-02-01T00:00:00.000Z |
|                                 |              | 2019-02-11T12:13:14.015Z | 11 فبراير                                           | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-28T12:13:14.015Z | 28 فبراير                                           | 2019-02-28T00:00:00.000Z |
| Day of year                     | Do           | 2019-02-11T12:13:14.015Z | 42                                                  | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-12-31T12:13:14.015Z | 365                                                 | 2019-12-31T00:00:00.000Z |
| Day of week (formatting)        | E            | 2019-02-11T12:13:14.015Z | اثنين                                               | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | جمعة                                                | 2019-02-15T00:00:00.000Z |
|                                 | EE           | 2019-02-11T12:13:14.015Z | اثنين                                               | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | جمعة                                                | 2019-02-15T00:00:00.000Z |
|                                 | EEE          | 2019-02-11T12:13:14.015Z | اثنين                                               | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | جمعة                                                | 2019-02-15T00:00:00.000Z |
|                                 | EEEE         | 2019-02-11T12:13:14.015Z | الاثنين                                              | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | الجمعة                                              | 2019-02-15T00:00:00.000Z |
|                                 | EEEEE        | 2019-02-11T12:13:14.015Z | ن                                                   | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | ج                                                   | 2019-02-15T00:00:00.000Z |
|                                 | EEEEEE       | 2019-02-11T12:13:14.015Z | اثنين                                               | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | جمعة                                                | 2019-02-15T00:00:00.000Z |
| ISO day of week (formatting)    | io           | 2019-02-11T12:13:14.015Z | 1                                                   | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | 5                                                   | 2019-02-15T00:00:00.000Z |
|                                 | iii          | 2019-02-11T12:13:14.015Z | اثنين                                               | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | جمعة                                                | 2019-02-15T00:00:00.000Z |
|                                 | iiii         | 2019-02-11T12:13:14.015Z | الاثنين                                              | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | الجمعة                                              | 2019-02-15T00:00:00.000Z |
|                                 | iiiii        | 2019-02-11T12:13:14.015Z | ن                                                   | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | ج                                                   | 2019-02-15T00:00:00.000Z |
|                                 | iiiiii       | 2019-02-11T12:13:14.015Z | اثنين                                               | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | جمعة                                                | 2019-02-15T00:00:00.000Z |
| Local day of week (formatting)  | eo           | 2019-02-11T12:13:14.015Z | 2                                                   | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | 6                                                   | 2019-02-15T00:00:00.000Z |
|                                 | eee          | 2019-02-11T12:13:14.015Z | اثنين                                               | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | جمعة                                                | 2019-02-15T00:00:00.000Z |
|                                 | eeee         | 2019-02-11T12:13:14.015Z | الاثنين                                              | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | الجمعة                                              | 2019-02-15T00:00:00.000Z |
|                                 | eeeee        | 2019-02-11T12:13:14.015Z | ن                                                   | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | ج                                                   | 2019-02-15T00:00:00.000Z |
|                                 | eeeeee       | 2019-02-11T12:13:14.015Z | اثنين                                               | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | جمعة                                                | 2019-02-15T00:00:00.000Z |
| Local day of week (stand-alone) | co           | 2019-02-11T12:13:14.015Z | 2                                                   | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | 6                                                   | 2019-02-15T00:00:00.000Z |
|                                 | ccc          | 2019-02-11T12:13:14.015Z | اثنين                                               | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | جمعة                                                | 2019-02-15T00:00:00.000Z |
|                                 | cccc         | 2019-02-11T12:13:14.015Z | الاثنين                                              | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | الجمعة                                              | 2019-02-15T00:00:00.000Z |
|                                 | ccccc        | 2019-02-11T12:13:14.015Z | ن                                                   | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | ج                                                   | 2019-02-15T00:00:00.000Z |
|                                 | cccccc       | 2019-02-11T12:13:14.015Z | اثنين                                               | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-15T12:13:14.015Z | جمعة                                                | 2019-02-15T00:00:00.000Z |
| AM, PM                          | a            | 2019-02-11T11:13:14.015Z | ص                                                   | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-11T14:13:14.015Z | م                                                   | 2019-02-11T12:00:00.000Z |
|                                 |              | 2019-02-11T19:13:14.015Z | م                                                   | 2019-02-11T12:00:00.000Z |
|                                 |              | 2019-02-11T02:13:14.015Z | ص                                                   | 2019-02-11T00:00:00.000Z |
|                                 | aa           | 2019-02-11T11:13:14.015Z | ص                                                   | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-11T14:13:14.015Z | م                                                   | 2019-02-11T12:00:00.000Z |
|                                 |              | 2019-02-11T19:13:14.015Z | م                                                   | 2019-02-11T12:00:00.000Z |
|                                 |              | 2019-02-11T02:13:14.015Z | ص                                                   | 2019-02-11T00:00:00.000Z |
|                                 | aaa          | 2019-02-11T11:13:14.015Z | ص                                                   | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-11T14:13:14.015Z | م                                                   | 2019-02-11T12:00:00.000Z |
|                                 |              | 2019-02-11T19:13:14.015Z | م                                                   | 2019-02-11T12:00:00.000Z |
|                                 |              | 2019-02-11T02:13:14.015Z | ص                                                   | 2019-02-11T00:00:00.000Z |
|                                 | aaaa         | 2019-02-11T11:13:14.015Z | ص                                                   | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-11T14:13:14.015Z | م                                                   | 2019-02-11T12:00:00.000Z |
|                                 |              | 2019-02-11T19:13:14.015Z | م                                                   | 2019-02-11T12:00:00.000Z |
|                                 |              | 2019-02-11T02:13:14.015Z | ص                                                   | 2019-02-11T00:00:00.000Z |
|                                 | aaaaa        | 2019-02-11T11:13:14.015Z | ص                                                   | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-11T14:13:14.015Z | م                                                   | 2019-02-11T12:00:00.000Z |
|                                 |              | 2019-02-11T19:13:14.015Z | م                                                   | 2019-02-11T12:00:00.000Z |
|                                 |              | 2019-02-11T02:13:14.015Z | ص                                                   | 2019-02-11T00:00:00.000Z |
| AM, PM, noon, midnight          | b            | 2019-02-11T11:13:14.015Z | ص                                                   | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-11T14:13:14.015Z | م                                                   | 2019-02-11T12:00:00.000Z |
|                                 |              | 2019-02-11T19:13:14.015Z | م                                                   | 2019-02-11T12:00:00.000Z |
|                                 |              | 2019-02-11T02:13:14.015Z | ص                                                   | 2019-02-11T00:00:00.000Z |
|                                 | bb           | 2019-02-11T11:13:14.015Z | ص                                                   | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-11T14:13:14.015Z | م                                                   | 2019-02-11T12:00:00.000Z |
|                                 |              | 2019-02-11T19:13:14.015Z | م                                                   | 2019-02-11T12:00:00.000Z |
|                                 |              | 2019-02-11T02:13:14.015Z | ص                                                   | 2019-02-11T00:00:00.000Z |
|                                 | bbb          | 2019-02-11T11:13:14.015Z | ص                                                   | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-11T14:13:14.015Z | م                                                   | 2019-02-11T12:00:00.000Z |
|                                 |              | 2019-02-11T19:13:14.015Z | م                                                   | 2019-02-11T12:00:00.000Z |
|                                 |              | 2019-02-11T02:13:14.015Z | ص                                                   | 2019-02-11T00:00:00.000Z |
|                                 | bbbb         | 2019-02-11T11:13:14.015Z | ص                                                   | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-11T14:13:14.015Z | م                                                   | 2019-02-11T12:00:00.000Z |
|                                 |              | 2019-02-11T19:13:14.015Z | م                                                   | 2019-02-11T12:00:00.000Z |
|                                 |              | 2019-02-11T02:13:14.015Z | ص                                                   | 2019-02-11T00:00:00.000Z |
|                                 | bbbbb        | 2019-02-11T11:13:14.015Z | ص                                                   | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-11T14:13:14.015Z | م                                                   | 2019-02-11T12:00:00.000Z |
|                                 |              | 2019-02-11T19:13:14.015Z | م                                                   | 2019-02-11T12:00:00.000Z |
|                                 |              | 2019-02-11T02:13:14.015Z | ص                                                   | 2019-02-11T00:00:00.000Z |
| Flexible day period             | B            | 2019-02-11T11:13:14.015Z | في الصباح                                           | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-11T14:13:14.015Z | بعد الظهر                                           | 2019-02-11T12:00:00.000Z |
|                                 |              | 2019-02-11T19:13:14.015Z | في المساء                                           | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-11T02:13:14.015Z | في الليل                                            | 2019-02-11T00:00:00.000Z |
|                                 | BB           | 2019-02-11T11:13:14.015Z | في الصباح                                           | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-11T14:13:14.015Z | بعد الظهر                                           | 2019-02-11T12:00:00.000Z |
|                                 |              | 2019-02-11T19:13:14.015Z | في المساء                                           | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-11T02:13:14.015Z | في الليل                                            | 2019-02-11T00:00:00.000Z |
|                                 | BBB          | 2019-02-11T11:13:14.015Z | في الصباح                                           | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-11T14:13:14.015Z | بعد الظهر                                           | 2019-02-11T12:00:00.000Z |
|                                 |              | 2019-02-11T19:13:14.015Z | في المساء                                           | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-11T02:13:14.015Z | في الليل                                            | 2019-02-11T00:00:00.000Z |
|                                 | BBBB         | 2019-02-11T11:13:14.015Z | في الصباح                                           | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-11T14:13:14.015Z | بعد الظهر                                           | 2019-02-11T12:00:00.000Z |
|                                 |              | 2019-02-11T19:13:14.015Z | في المساء                                           | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-11T02:13:14.015Z | في الليل                                            | 2019-02-11T00:00:00.000Z |
|                                 | BBBBB        | 2019-02-11T11:13:14.015Z | في الصباح                                           | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-11T14:13:14.015Z | بعد الظهر                                           | 2019-02-11T12:00:00.000Z |
|                                 |              | 2019-02-11T19:13:14.015Z | في المساء                                           | 2019-02-11T00:00:00.000Z |
|                                 |              | 2019-02-11T02:13:14.015Z | في الليل                                            | 2019-02-11T00:00:00.000Z |
| Hour [1-12]                     | ho           | 2019-02-11T11:13:14.015Z | 11                                                  | 2019-02-11T11:00:00.000Z |
|                                 |              | 2019-02-11T23:13:14.015Z | 11                                                  | 2019-02-11T23:00:00.000Z |
| Hour [0-23]                     | Ho           | 2019-02-11T11:13:14.015Z | 11                                                  | 2019-02-11T11:00:00.000Z |
|                                 |              | 2019-02-11T23:13:14.015Z | 23                                                  | 2019-02-11T23:00:00.000Z |
| Hour [0-11]                     | Ko           | 2019-02-11T11:13:14.015Z | 11                                                  | 2019-02-11T11:00:00.000Z |
|                                 |              | 2019-02-11T23:13:14.015Z | 11                                                  | 2019-02-11T23:00:00.000Z |
| Hour [1-24]                     | ko           | 2019-02-11T11:13:14.015Z | 11                                                  | 2019-02-11T11:00:00.000Z |
|                                 |              | 2019-02-11T23:13:14.015Z | 23                                                  | 2019-02-11T23:00:00.000Z |
| Minute                          | mo           | 2019-01-01T12:01:14.015Z | 1                                                   | 2019-01-01T12:01:00.000Z |
|                                 |              | 2019-04-01T12:55:14.015Z | 55                                                  | 2019-04-01T12:55:00.000Z |
| Second                          | so           | 2019-01-01T12:13:01.015Z | 1                                                   | 2019-01-01T12:13:01.000Z |
|                                 |              | 2019-04-01T12:13:55.015Z | 55                                                  | 2019-04-01T12:13:55.000Z |
| Long localized date             | P            | 1987-01-11T12:13:14.015Z | 11/01/1987                                          | 1987-01-11T00:00:00.000Z |
|                                 |              | 1987-02-11T12:13:14.015Z | 11/02/1987                                          | 1987-02-11T00:00:00.000Z |
|                                 |              | 1987-03-11T12:13:14.015Z | 11/03/1987                                          | 1987-03-11T00:00:00.000Z |
|                                 |              | 1987-04-11T12:13:14.015Z | 11/04/1987                                          | 1987-04-11T00:00:00.000Z |
|                                 |              | 1453-05-29T23:59:59.999Z | 29/05/1453                                          | 1453-05-29T00:00:00.000Z |
|                                 |              | 1987-06-11T12:13:14.015Z | 11/06/1987                                          | 1987-06-11T00:00:00.000Z |
|                                 |              | 1987-07-11T12:13:14.015Z | 11/07/1987                                          | 1987-07-11T00:00:00.000Z |
|                                 |              | 1987-08-11T12:13:14.015Z | 11/08/1987                                          | 1987-08-11T00:00:00.000Z |
|                                 |              | 1987-09-11T12:13:14.015Z | 11/09/1987                                          | 1987-09-11T00:00:00.000Z |
|                                 |              | 1987-10-11T12:13:14.015Z | 11/10/1987                                          | 1987-10-11T00:00:00.000Z |
|                                 |              | 1987-11-11T12:13:14.015Z | 11/11/1987                                          | 1987-11-11T00:00:00.000Z |
|                                 |              | 1987-12-11T12:13:14.015Z | 11/12/1987                                          | 1987-12-11T00:00:00.000Z |
|                                 | PP           | 1987-01-11T12:13:14.015Z | 11/ينا/1987                                         | 1987-01-11T00:00:00.000Z |
|                                 |              | 1987-02-11T12:13:14.015Z | 11/فبر/1987                                         | 1987-02-11T00:00:00.000Z |
|                                 |              | 1987-03-11T12:13:14.015Z | 11/مارس/1987                                        | 1987-03-11T00:00:00.000Z |
|                                 |              | 1987-04-11T12:13:14.015Z | 11/أبريل/1987                                       | 1987-04-11T00:00:00.000Z |
|                                 |              | 1453-05-29T23:59:59.999Z | 29/مايو/1453                                        | 1453-05-29T00:00:00.000Z |
|                                 |              | 1987-06-11T12:13:14.015Z | 11/يونـ/1987                                        | 1987-06-11T00:00:00.000Z |
|                                 |              | 1987-07-11T12:13:14.015Z | 11/يولـ/1987                                        | 1987-07-11T00:00:00.000Z |
|                                 |              | 1987-08-11T12:13:14.015Z | 11/أغسـ/1987                                        | 1987-08-11T00:00:00.000Z |
|                                 |              | 1987-09-11T12:13:14.015Z | 11/سبتـ/1987                                        | 1987-09-11T00:00:00.000Z |
|                                 |              | 1987-10-11T12:13:14.015Z | 11/أكتـ/1987                                        | 1987-10-11T00:00:00.000Z |
|                                 |              | 1987-11-11T12:13:14.015Z | 11/نوفـ/1987                                        | 1987-11-11T00:00:00.000Z |
|                                 |              | 1987-12-11T12:13:14.015Z | 11/ديسـ/1987                                        | 1987-12-11T00:00:00.000Z |
|                                 | PPP          | 1987-01-11T12:13:14.015Z | 11 يناير 1987                                       | 1987-01-11T00:00:00.000Z |
|                                 |              | 1987-02-11T12:13:14.015Z | 11 فبراير 1987                                      | 1987-02-11T00:00:00.000Z |
|                                 |              | 1987-03-11T12:13:14.015Z | 11 مارس 1987                                        | 1987-03-11T00:00:00.000Z |
|                                 |              | 1987-04-11T12:13:14.015Z | 11 أبريل 1987                                       | 1987-04-11T00:00:00.000Z |
|                                 |              | 1453-05-29T23:59:59.999Z | 29 مايو 1453                                        | 1453-05-29T00:00:00.000Z |
|                                 |              | 1987-06-11T12:13:14.015Z | 11 يونيو 1987                                       | 1987-06-11T00:00:00.000Z |
|                                 |              | 1987-07-11T12:13:14.015Z | 11 يوليو 1987                                       | 1987-07-11T00:00:00.000Z |
|                                 |              | 1987-08-11T12:13:14.015Z | 11 أغسطس 1987                                       | 1987-08-11T00:00:00.000Z |
|                                 |              | 1987-09-11T12:13:14.015Z | 11 سبتمبر 1987                                      | 1987-09-11T00:00:00.000Z |
|                                 |              | 1987-10-11T12:13:14.015Z | 11 أكتوبر 1987                                      | 1987-10-11T00:00:00.000Z |
|                                 |              | 1987-11-11T12:13:14.015Z | 11 نوفمبر 1987                                      | 1987-11-11T00:00:00.000Z |
|                                 |              | 1987-12-11T12:13:14.015Z | 11 ديسمبر 1987                                      | 1987-12-11T00:00:00.000Z |
|                                 | PPPP         | 1987-01-11T12:13:14.015Z | الأحد، 11 يناير 1987                                 | 1987-01-11T00:00:00.000Z |
|                                 |              | 1987-02-11T12:13:14.015Z | الأربعاء، 11 فبراير 1987                             | 1987-02-11T00:00:00.000Z |
|                                 |              | 1987-03-11T12:13:14.015Z | الأربعاء، 11 مارس 1987                               | 1987-03-11T00:00:00.000Z |
|                                 |              | 1987-04-11T12:13:14.015Z | السبت، 11 أبريل 1987                                | 1987-04-11T00:00:00.000Z |
|                                 |              | 1453-05-29T23:59:59.999Z | الأحد، 29 مايو 1453                                  | 1453-05-29T00:00:00.000Z |
|                                 |              | 1987-06-11T12:13:14.015Z | الخميس، 11 يونيو 1987                               | 1987-06-11T00:00:00.000Z |
|                                 |              | 1987-07-11T12:13:14.015Z | السبت، 11 يوليو 1987                                | 1987-07-11T00:00:00.000Z |
|                                 |              | 1987-08-11T12:13:14.015Z | الثلاثاء، 11 أغسطس 1987                              | 1987-08-11T00:00:00.000Z |
|                                 |              | 1987-09-11T12:13:14.015Z | الجمعة، 11 سبتمبر 1987                              | 1987-09-11T00:00:00.000Z |
|                                 |              | 1987-10-11T12:13:14.015Z | الأحد، 11 أكتوبر 1987                                | 1987-10-11T00:00:00.000Z |
|                                 |              | 1987-11-11T12:13:14.015Z | الأربعاء، 11 نوفمبر 1987                             | 1987-11-11T00:00:00.000Z |
|                                 |              | 1987-12-11T12:13:14.015Z | الجمعة، 11 ديسمبر 1987                              | 1987-12-11T00:00:00.000Z |
| Long localized time             | p            | 1987-01-11T12:13:14.015Z | 12:13 م                                             | 1987-01-11T12:13:00.000Z |
|                                 |              | 1987-02-11T12:13:14.015Z | 12:13 م                                             | 1987-02-11T12:13:00.000Z |
|                                 |              | 1987-03-11T12:13:14.015Z | 12:13 م                                             | 1987-03-11T12:13:00.000Z |
|                                 |              | 1987-04-11T12:13:14.015Z | 12:13 م                                             | 1987-04-11T12:13:00.000Z |
|                                 |              | 1453-05-29T23:59:59.999Z | 11:59 م                                             | 1453-05-29T23:59:00.000Z |
|                                 |              | 1987-06-11T12:13:14.015Z | 12:13 م                                             | 1987-06-11T12:13:00.000Z |
|                                 |              | 1987-07-11T12:13:14.015Z | 12:13 م                                             | 1987-07-11T12:13:00.000Z |
|                                 |              | 1987-08-11T12:13:14.015Z | 12:13 م                                             | 1987-08-11T12:13:00.000Z |
|                                 |              | 1987-09-11T12:13:14.015Z | 12:13 م                                             | 1987-09-11T12:13:00.000Z |
|                                 |              | 1987-10-11T12:13:14.015Z | 12:13 م                                             | 1987-10-11T12:13:00.000Z |
|                                 |              | 1987-11-11T12:13:14.015Z | 12:13 م                                             | 1987-11-11T12:13:00.000Z |
|                                 |              | 1987-12-11T12:13:14.015Z | 12:13 م                                             | 1987-12-11T12:13:00.000Z |
|                                 | pp           | 1987-01-11T12:13:14.015Z | 12:13:14 م                                          | 1987-01-11T12:13:14.000Z |
|                                 |              | 1987-02-11T12:13:14.015Z | 12:13:14 م                                          | 1987-02-11T12:13:14.000Z |
|                                 |              | 1987-03-11T12:13:14.015Z | 12:13:14 م                                          | 1987-03-11T12:13:14.000Z |
|                                 |              | 1987-04-11T12:13:14.015Z | 12:13:14 م                                          | 1987-04-11T12:13:14.000Z |
|                                 |              | 1453-05-29T23:59:59.999Z | 11:59:59 م                                          | 1453-05-29T23:59:59.000Z |
|                                 |              | 1987-06-11T12:13:14.015Z | 12:13:14 م                                          | 1987-06-11T12:13:14.000Z |
|                                 |              | 1987-07-11T12:13:14.015Z | 12:13:14 م                                          | 1987-07-11T12:13:14.000Z |
|                                 |              | 1987-08-11T12:13:14.015Z | 12:13:14 م                                          | 1987-08-11T12:13:14.000Z |
|                                 |              | 1987-09-11T12:13:14.015Z | 12:13:14 م                                          | 1987-09-11T12:13:14.000Z |
|                                 |              | 1987-10-11T12:13:14.015Z | 12:13:14 م                                          | 1987-10-11T12:13:14.000Z |
|                                 |              | 1987-11-11T12:13:14.015Z | 12:13:14 م                                          | 1987-11-11T12:13:14.000Z |
|                                 |              | 1987-12-11T12:13:14.015Z | 12:13:14 م                                          | 1987-12-11T12:13:14.000Z |
|                                 | ppp          | 1987-01-11T12:13:14.015Z | 12:13:14 م GMT+0                                    | Errored                  |
|                                 |              | 1987-02-11T12:13:14.015Z | 12:13:14 م GMT+0                                    | Errored                  |
|                                 |              | 1987-03-11T12:13:14.015Z | 12:13:14 م GMT+0                                    | Errored                  |
|                                 |              | 1987-04-11T12:13:14.015Z | 12:13:14 م GMT+0                                    | Errored                  |
|                                 |              | 1453-05-29T23:59:59.999Z | 11:59:59 م GMT+0                                    | Errored                  |
|                                 |              | 1987-06-11T12:13:14.015Z | 12:13:14 م GMT+0                                    | Errored                  |
|                                 |              | 1987-07-11T12:13:14.015Z | 12:13:14 م GMT+0                                    | Errored                  |
|                                 |              | 1987-08-11T12:13:14.015Z | 12:13:14 م GMT+0                                    | Errored                  |
|                                 |              | 1987-09-11T12:13:14.015Z | 12:13:14 م GMT+0                                    | Errored                  |
|                                 |              | 1987-10-11T12:13:14.015Z | 12:13:14 م GMT+0                                    | Errored                  |
|                                 |              | 1987-11-11T12:13:14.015Z | 12:13:14 م GMT+0                                    | Errored                  |
|                                 |              | 1987-12-11T12:13:14.015Z | 12:13:14 م GMT+0                                    | Errored                  |
|                                 | pppp         | 1987-01-11T12:13:14.015Z | 12:13:14 م GMT+00:00                                | Errored                  |
|                                 |              | 1987-02-11T12:13:14.015Z | 12:13:14 م GMT+00:00                                | Errored                  |
|                                 |              | 1987-03-11T12:13:14.015Z | 12:13:14 م GMT+00:00                                | Errored                  |
|                                 |              | 1987-04-11T12:13:14.015Z | 12:13:14 م GMT+00:00                                | Errored                  |
|                                 |              | 1453-05-29T23:59:59.999Z | 11:59:59 م GMT+00:00                                | Errored                  |
|                                 |              | 1987-06-11T12:13:14.015Z | 12:13:14 م GMT+00:00                                | Errored                  |
|                                 |              | 1987-07-11T12:13:14.015Z | 12:13:14 م GMT+00:00                                | Errored                  |
|                                 |              | 1987-08-11T12:13:14.015Z | 12:13:14 م GMT+00:00                                | Errored                  |
|                                 |              | 1987-09-11T12:13:14.015Z | 12:13:14 م GMT+00:00                                | Errored                  |
|                                 |              | 1987-10-11T12:13:14.015Z | 12:13:14 م GMT+00:00                                | Errored                  |
|                                 |              | 1987-11-11T12:13:14.015Z | 12:13:14 م GMT+00:00                                | Errored                  |
|                                 |              | 1987-12-11T12:13:14.015Z | 12:13:14 م GMT+00:00                                | Errored                  |
| Combination of date and time    | Pp           | 1987-01-11T12:13:14.015Z | 11/01/1987, 12:13 م                                 | 1987-01-11T12:13:00.000Z |
|                                 |              | 1987-02-11T12:13:14.015Z | 11/02/1987, 12:13 م                                 | 1987-02-11T12:13:00.000Z |
|                                 |              | 1987-03-11T12:13:14.015Z | 11/03/1987, 12:13 م                                 | 1987-03-11T12:13:00.000Z |
|                                 |              | 1987-04-11T12:13:14.015Z | 11/04/1987, 12:13 م                                 | 1987-04-11T12:13:00.000Z |
|                                 |              | 1453-05-29T23:59:59.999Z | 29/05/1453, 11:59 م                                 | 1453-05-29T23:59:00.000Z |
|                                 |              | 1987-06-11T12:13:14.015Z | 11/06/1987, 12:13 م                                 | 1987-06-11T12:13:00.000Z |
|                                 |              | 1987-07-11T12:13:14.015Z | 11/07/1987, 12:13 م                                 | 1987-07-11T12:13:00.000Z |
|                                 |              | 1987-08-11T12:13:14.015Z | 11/08/1987, 12:13 م                                 | 1987-08-11T12:13:00.000Z |
|                                 |              | 1987-09-11T12:13:14.015Z | 11/09/1987, 12:13 م                                 | 1987-09-11T12:13:00.000Z |
|                                 |              | 1987-10-11T12:13:14.015Z | 11/10/1987, 12:13 م                                 | 1987-10-11T12:13:00.000Z |
|                                 |              | 1987-11-11T12:13:14.015Z | 11/11/1987, 12:13 م                                 | 1987-11-11T12:13:00.000Z |
|                                 |              | 1987-12-11T12:13:14.015Z | 11/12/1987, 12:13 م                                 | 1987-12-11T12:13:00.000Z |
|                                 | PPpp         | 1987-01-11T12:13:14.015Z | 11/ينا/1987, 12:13:14 م                             | 1987-01-11T12:13:14.000Z |
|                                 |              | 1987-02-11T12:13:14.015Z | 11/فبر/1987, 12:13:14 م                             | 1987-02-11T12:13:14.000Z |
|                                 |              | 1987-03-11T12:13:14.015Z | 11/مارس/1987, 12:13:14 م                            | 1987-03-11T12:13:14.000Z |
|                                 |              | 1987-04-11T12:13:14.015Z | 11/أبريل/1987, 12:13:14 م                           | 1987-04-11T12:13:14.000Z |
|                                 |              | 1453-05-29T23:59:59.999Z | 29/مايو/1453, 11:59:59 م                            | 1453-05-29T23:59:59.000Z |
|                                 |              | 1987-06-11T12:13:14.015Z | 11/يونـ/1987, 12:13:14 م                            | 1987-06-11T12:13:14.000Z |
|                                 |              | 1987-07-11T12:13:14.015Z | 11/يولـ/1987, 12:13:14 م                            | 1987-07-11T12:13:14.000Z |
|                                 |              | 1987-08-11T12:13:14.015Z | 11/أغسـ/1987, 12:13:14 م                            | 1987-08-11T12:13:14.000Z |
|                                 |              | 1987-09-11T12:13:14.015Z | 11/سبتـ/1987, 12:13:14 م                            | 1987-09-11T12:13:14.000Z |
|                                 |              | 1987-10-11T12:13:14.015Z | 11/أكتـ/1987, 12:13:14 م                            | 1987-10-11T12:13:14.000Z |
|                                 |              | 1987-11-11T12:13:14.015Z | 11/نوفـ/1987, 12:13:14 م                            | 1987-11-11T12:13:14.000Z |
|                                 |              | 1987-12-11T12:13:14.015Z | 11/ديسـ/1987, 12:13:14 م                            | 1987-12-11T12:13:14.000Z |
|                                 | PPPppp       | 1987-01-11T12:13:14.015Z | 11 يناير 1987 الساعة 12:13:14 م GMT+0               | Errored                  |
|                                 |              | 1987-02-11T12:13:14.015Z | 11 فبراير 1987 الساعة 12:13:14 م GMT+0              | Errored                  |
|                                 |              | 1987-03-11T12:13:14.015Z | 11 مارس 1987 الساعة 12:13:14 م GMT+0                | Errored                  |
|                                 |              | 1987-04-11T12:13:14.015Z | 11 أبريل 1987 الساعة 12:13:14 م GMT+0               | Errored                  |
|                                 |              | 1453-05-29T23:59:59.999Z | 29 مايو 1453 الساعة 11:59:59 م GMT+0                | Errored                  |
|                                 |              | 1987-06-11T12:13:14.015Z | 11 يونيو 1987 الساعة 12:13:14 م GMT+0               | Errored                  |
|                                 |              | 1987-07-11T12:13:14.015Z | 11 يوليو 1987 الساعة 12:13:14 م GMT+0               | Errored                  |
|                                 |              | 1987-08-11T12:13:14.015Z | 11 أغسطس 1987 الساعة 12:13:14 م GMT+0               | Errored                  |
|                                 |              | 1987-09-11T12:13:14.015Z | 11 سبتمبر 1987 الساعة 12:13:14 م GMT+0              | Errored                  |
|                                 |              | 1987-10-11T12:13:14.015Z | 11 أكتوبر 1987 الساعة 12:13:14 م GMT+0              | Errored                  |
|                                 |              | 1987-11-11T12:13:14.015Z | 11 نوفمبر 1987 الساعة 12:13:14 م GMT+0              | Errored                  |
|                                 |              | 1987-12-11T12:13:14.015Z | 11 ديسمبر 1987 الساعة 12:13:14 م GMT+0              | Errored                  |
|                                 | PPPPpppp     | 1987-01-11T12:13:14.015Z | الأحد، 11 يناير 1987 الساعة 12:13:14 م GMT+00:00     | Errored                  |
|                                 |              | 1987-02-11T12:13:14.015Z | الأربعاء، 11 فبراير 1987 الساعة 12:13:14 م GMT+00:00 | Errored                  |
|                                 |              | 1987-03-11T12:13:14.015Z | الأربعاء، 11 مارس 1987 الساعة 12:13:14 م GMT+00:00   | Errored                  |
|                                 |              | 1987-04-11T12:13:14.015Z | السبت، 11 أبريل 1987 الساعة 12:13:14 م GMT+00:00    | Errored                  |
|                                 |              | 1453-05-29T23:59:59.999Z | الأحد، 29 مايو 1453 الساعة 11:59:59 م GMT+00:00      | Errored                  |
|                                 |              | 1987-06-11T12:13:14.015Z | الخميس، 11 يونيو 1987 الساعة 12:13:14 م GMT+00:00   | Errored                  |
|                                 |              | 1987-07-11T12:13:14.015Z | السبت، 11 يوليو 1987 الساعة 12:13:14 م GMT+00:00    | Errored                  |
|                                 |              | 1987-08-11T12:13:14.015Z | الثلاثاء، 11 أغسطس 1987 الساعة 12:13:14 م GMT+00:00  | Errored                  |
|                                 |              | 1987-09-11T12:13:14.015Z | الجمعة، 11 سبتمبر 1987 الساعة 12:13:14 م GMT+00:00  | Errored                  |
|                                 |              | 1987-10-11T12:13:14.015Z | الأحد، 11 أكتوبر 1987 الساعة 12:13:14 م GMT+00:00    | Errored                  |
|                                 |              | 1987-11-11T12:13:14.015Z | الأربعاء، 11 نوفمبر 1987 الساعة 12:13:14 م GMT+00:00 | Errored                  |
|                                 |              | 1987-12-11T12:13:14.015Z | الجمعة، 11 ديسمبر 1987 الساعة 12:13:14 م GMT+00:00  | Errored                  |

## `formatDistance`

If now is January 1st, 2000, 00:00.

| Date                     | Result        | `includeSeconds: true` | `addSuffix: true`    |
| ------------------------ | ------------- | ---------------------- | -------------------- |
| 2006-01-01T00:00:00.000Z | حوالي 6 سنين  | حوالي 6 سنين           | في خلال حوالي 6 سنين  |
| 2005-01-01T00:00:00.000Z | حوالي 5 سنين  | حوالي 5 سنين           | في خلال حوالي 5 سنين  |
| 2004-01-01T00:00:00.000Z | حوالي 4 سنين  | حوالي 4 سنين           | في خلال حوالي 4 سنين  |
| 2003-01-01T00:00:00.000Z | حوالي 3 سنين  | حوالي 3 سنين           | في خلال حوالي 3 سنين  |
| 2002-01-01T00:00:00.000Z | حوالي سنتين   | حوالي سنتين            | في خلال حوالي سنتين   |
| 2001-06-01T00:00:00.000Z | أكثر من سنة   | أكثر من سنة            | في خلال أكثر من سنة   |
| 2001-02-01T00:00:00.000Z | حوالي سنة     | حوالي سنة              | في خلال حوالي سنة     |
| 2001-01-01T00:00:00.000Z | حوالي سنة     | حوالي سنة              | في خلال حوالي سنة     |
| 2000-06-01T00:00:00.000Z | 5 أشهر        | 5 أشهر                 | في خلال 5 أشهر        |
| 2000-03-01T00:00:00.000Z | شهرين         | شهرين                  | في خلال شهرين         |
| 2000-02-01T00:00:00.000Z | حوالي شهر     | حوالي شهر              | في خلال حوالي شهر     |
| 2000-01-15T00:00:00.000Z | 14 يوم        | 14 يوم                 | في خلال 14 يوم        |
| 2000-01-02T00:00:00.000Z | يوم           | يوم                    | في خلال يوم           |
| 2000-01-01T06:00:00.000Z | حوالي 6 ساعات | حوالي 6 ساعات          | في خلال حوالي 6 ساعات |
| 2000-01-01T01:00:00.000Z | حوالي ساعة    | حوالي ساعة             | في خلال حوالي ساعة    |
| 2000-01-01T00:45:00.000Z | حوالي ساعة    | حوالي ساعة             | في خلال حوالي ساعة    |
| 2000-01-01T00:30:00.000Z | 30 دقيقة      | 30 دقيقة               | في خلال 30 دقيقة      |
| 2000-01-01T00:15:00.000Z | 15 دقيقة      | 15 دقيقة               | في خلال 15 دقيقة      |
| 2000-01-01T00:01:00.000Z | دقيقة         | دقيقة                  | في خلال دقيقة         |
| 2000-01-01T00:00:25.000Z | أقل من دقيقة  | نص دقيقة               | في خلال أقل من دقيقة  |
| 2000-01-01T00:00:15.000Z | أقل من دقيقة  | أقل من 20 ثانية        | في خلال أقل من دقيقة  |
| 2000-01-01T00:00:05.000Z | أقل من دقيقة  | أقل من 10 ثواني        | في خلال أقل من دقيقة  |
| 2000-01-01T00:00:00.000Z | أقل من دقيقة  | أقل من 5 ثواني         | منذ أقل من دقيقة     |
| 1999-12-31T23:59:55.000Z | أقل من دقيقة  | أقل من 10 ثواني        | منذ أقل من دقيقة     |
| 1999-12-31T23:59:45.000Z | أقل من دقيقة  | أقل من 20 ثانية        | منذ أقل من دقيقة     |
| 1999-12-31T23:59:35.000Z | أقل من دقيقة  | نص دقيقة               | منذ أقل من دقيقة     |
| 1999-12-31T23:59:00.000Z | دقيقة         | دقيقة                  | منذ دقيقة            |
| 1999-12-31T23:45:00.000Z | 15 دقيقة      | 15 دقيقة               | منذ 15 دقيقة         |
| 1999-12-31T23:30:00.000Z | 30 دقيقة      | 30 دقيقة               | منذ 30 دقيقة         |
| 1999-12-31T23:15:00.000Z | حوالي ساعة    | حوالي ساعة             | منذ حوالي ساعة       |
| 1999-12-31T23:00:00.000Z | حوالي ساعة    | حوالي ساعة             | منذ حوالي ساعة       |
| 1999-12-31T18:00:00.000Z | حوالي 6 ساعات | حوالي 6 ساعات          | منذ حوالي 6 ساعات    |
| 1999-12-30T00:00:00.000Z | يومين         | يومين                  | منذ يومين            |
| 1999-12-15T00:00:00.000Z | 17 يوم        | 17 يوم                 | منذ 17 يوم           |
| 1999-12-01T00:00:00.000Z | حوالي شهر     | حوالي شهر              | منذ حوالي شهر        |
| 1999-11-01T00:00:00.000Z | شهرين         | شهرين                  | منذ شهرين            |
| 1999-06-01T00:00:00.000Z | 7 أشهر        | 7 أشهر                 | منذ 7 أشهر           |
| 1999-01-01T00:00:00.000Z | حوالي سنة     | حوالي سنة              | منذ حوالي سنة        |
| 1998-12-01T00:00:00.000Z | حوالي سنة     | حوالي سنة              | منذ حوالي سنة        |
| 1998-06-01T00:00:00.000Z | أكثر من سنة   | أكثر من سنة            | منذ أكثر من سنة      |
| 1998-01-01T00:00:00.000Z | حوالي سنتين   | حوالي سنتين            | منذ حوالي سنتين      |
| 1997-01-01T00:00:00.000Z | حوالي 3 سنين  | حوالي 3 سنين           | منذ حوالي 3 سنين     |
| 1996-01-01T00:00:00.000Z | حوالي 4 سنين  | حوالي 4 سنين           | منذ حوالي 4 سنين     |
| 1995-01-01T00:00:00.000Z | حوالي 5 سنين  | حوالي 5 سنين           | منذ حوالي 5 سنين     |
| 1994-01-01T00:00:00.000Z | حوالي 6 سنين  | حوالي 6 سنين           | منذ حوالي 6 سنين     |

## `formatDistanceStrict`

If now is January 1st, 2000, 00:00.

| Date                     | Result   | `addSuffix: true` | With forced unit (i.e. `hour`) |
| ------------------------ | -------- | ----------------- | ------------------------------ |
| 2006-01-01T00:00:00.000Z | 6 أعوام  | في خلال 6 أعوام    | 52608 ساعة                     |
| 2005-01-01T00:00:00.000Z | 5 أعوام  | في خلال 5 أعوام    | 43848 ساعة                     |
| 2004-01-01T00:00:00.000Z | 4 أعوام  | في خلال 4 أعوام    | 35064 ساعة                     |
| 2003-01-01T00:00:00.000Z | 3 أعوام  | في خلال 3 أعوام    | 26304 ساعة                     |
| 2002-01-01T00:00:00.000Z | عامين    | في خلال عامين      | 17544 ساعة                     |
| 2001-06-01T00:00:00.000Z | عام      | في خلال عام        | 12408 ساعة                     |
| 2001-02-01T00:00:00.000Z | عام      | في خلال عام        | 9528 ساعة                      |
| 2001-01-01T00:00:00.000Z | عام      | في خلال عام        | 8784 ساعة                      |
| 2000-06-01T00:00:00.000Z | 5 أشهر   | في خلال 5 أشهر     | 3648 ساعة                      |
| 2000-03-01T00:00:00.000Z | شهرين    | في خلال شهرين      | 1440 ساعة                      |
| 2000-02-01T00:00:00.000Z | شهر      | في خلال شهر        | 744 ساعة                       |
| 2000-01-15T00:00:00.000Z | 14 يوم   | في خلال 14 يوم     | 336 ساعة                       |
| 2000-01-02T00:00:00.000Z | يوم      | في خلال يوم        | 24 ساعة                        |
| 2000-01-01T06:00:00.000Z | 6 ساعات  | في خلال 6 ساعات    | 6 ساعات                        |
| 2000-01-01T01:00:00.000Z | ساعة     | في خلال ساعة       | ساعة                           |
| 2000-01-01T00:45:00.000Z | 45 دقيقة | في خلال 45 دقيقة   | ساعة                           |
| 2000-01-01T00:30:00.000Z | 30 دقيقة | في خلال 30 دقيقة   | ساعة                           |
| 2000-01-01T00:15:00.000Z | 15 دقيقة | في خلال 15 دقيقة   | 0 ساعات                        |
| 2000-01-01T00:01:00.000Z | دقيقة    | في خلال دقيقة      | 0 ساعات                        |
| 2000-01-01T00:00:25.000Z | 25 ثانية | في خلال 25 ثانية   | 0 ساعات                        |
| 2000-01-01T00:00:15.000Z | 15 ثانية | في خلال 15 ثانية   | 0 ساعات                        |
| 2000-01-01T00:00:05.000Z | 5 ثواني  | في خلال 5 ثواني    | 0 ساعات                        |
| 2000-01-01T00:00:00.000Z | 0 ثواني  | منذ 0 ثواني       | 0 ساعات                        |
| 1999-12-31T23:59:55.000Z | 5 ثواني  | منذ 5 ثواني       | 0 ساعات                        |
| 1999-12-31T23:59:45.000Z | 15 ثانية | منذ 15 ثانية      | 0 ساعات                        |
| 1999-12-31T23:59:35.000Z | 25 ثانية | منذ 25 ثانية      | 0 ساعات                        |
| 1999-12-31T23:59:00.000Z | دقيقة    | منذ دقيقة         | 0 ساعات                        |
| 1999-12-31T23:45:00.000Z | 15 دقيقة | منذ 15 دقيقة      | 0 ساعات                        |
| 1999-12-31T23:30:00.000Z | 30 دقيقة | منذ 30 دقيقة      | ساعة                           |
| 1999-12-31T23:15:00.000Z | 45 دقيقة | منذ 45 دقيقة      | ساعة                           |
| 1999-12-31T23:00:00.000Z | ساعة     | منذ ساعة          | ساعة                           |
| 1999-12-31T18:00:00.000Z | 6 ساعات  | منذ 6 ساعات       | 6 ساعات                        |
| 1999-12-30T00:00:00.000Z | يومين    | منذ يومين         | 48 ساعة                        |
| 1999-12-15T00:00:00.000Z | 17 يوم   | منذ 17 يوم        | 408 ساعة                       |
| 1999-12-01T00:00:00.000Z | شهر      | منذ شهر           | 744 ساعة                       |
| 1999-11-01T00:00:00.000Z | شهرين    | منذ شهرين         | 1464 ساعة                      |
| 1999-06-01T00:00:00.000Z | 7 أشهر   | منذ 7 أشهر        | 5136 ساعة                      |
| 1999-01-01T00:00:00.000Z | عام      | منذ عام           | 8760 ساعة                      |
| 1998-12-01T00:00:00.000Z | عام      | منذ عام           | 9504 ساعة                      |
| 1998-06-01T00:00:00.000Z | عامين    | منذ عامين         | 13896 ساعة                     |
| 1998-01-01T00:00:00.000Z | عامين    | منذ عامين         | 17520 ساعة                     |
| 1997-01-01T00:00:00.000Z | 3 أعوام  | منذ 3 أعوام       | 26280 ساعة                     |
| 1996-01-01T00:00:00.000Z | 4 أعوام  | منذ 4 أعوام       | 35064 ساعة                     |
| 1995-01-01T00:00:00.000Z | 5 أعوام  | منذ 5 أعوام       | 43824 ساعة                     |
| 1994-01-01T00:00:00.000Z | 6 أعوام  | منذ 6 أعوام       | 52584 ساعة                     |

## `formatRelative`

If now is January 1st, 2000, 00:00.

| Date                     | Result                         |
| ------------------------ | ------------------------------ |
| 2000-01-10T00:00:00.000Z | 10/01/2000                     |
| 2000-01-05T00:00:00.000Z | الأربعاء الساعة 12:00 ص         |
| 2000-01-02T00:00:00.000Z | بكرة الساعة 12:00 ص            |
| 2000-01-01T00:00:00.000Z | النهاردة الساعة 12:00 ص        |
| 1999-12-31T00:00:00.000Z | إمبارح الساعة 12:00 ص          |
| 1999-12-27T00:00:00.000Z | الاثنين اللي جاي الساعة 12:00 ص |
| 1999-12-21T00:00:00.000Z | 21/12/1999                     |

## `formatDuration`

| Duration      | Result   |
| ------------- | -------- |
| {"years":0}   | 0 أعوام  |
| {"years":1}   | عام      |
| {"years":2}   | عامين    |
| {"months":0}  | 0 أشهر   |
| {"months":1}  | شهر      |
| {"months":2}  | شهرين    |
| {"weeks":0}   | 0 أسابيع |
| {"weeks":1}   | أسبوع    |
| {"weeks":2}   | أسبوعين  |
| {"days":0}    | 0 أيام   |
| {"days":1}    | يوم      |
| {"days":2}    | يومين    |
| {"hours":0}   | 0 ساعات  |
| {"hours":1}   | ساعة     |
| {"hours":2}   | ساعتين   |
| {"minutes":0} | 0 دقايق  |
| {"minutes":1} | دقيقة    |
| {"minutes":2} | دقيقتين  |
| {"seconds":0} | 0 ثواني  |
| {"seconds":1} | ثانية    |
| {"seconds":2} | ثانيتين  |