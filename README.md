# Auto Repeat Field Overrides

A small Frappe app that adds **per-field overrides** to the built-in Auto Repeat
document, so the documents created by an Auto Repeat schedule can have their
field values rewritten — including relative date offsets such as `+7 days`,
static values, or Jinja expressions.

## Features

- Adds a `Field Overrides` table to every **Auto Repeat** document.
- Each override row picks a field on the reference doctype and provides a value.
- Date / Datetime fields accept a relative offset (e.g. `+7 days`, `+1 months`,
  `-3 days`) — relative to the auto-repeat's `next_schedule_date`.
- Any field accepts a Jinja expression with the following context:
  - `doc` — the new document being created
  - `source` — the original/reference document
  - `auto_repeat` — the Auto Repeat itself
  - `next_schedule_date`, `today`
  - `add_days`, `add_months`, `add_years`, `add_to_date`
- The field selector is populated dynamically from the reference doctype.

## Install

```bash
bench get-app https://example.com/auto_repeat_field_overrides.git
bench --site <sitename> install-app auto_repeat_field_overrides
```

After install, open any Auto Repeat document — there is a new **Field Overrides**
section near the bottom of the form.

## How it works

- A custom child doctype `Auto Repeat Field Override` ships with the app.
- The `field_overrides` Table custom field is added to **Auto Repeat** at install
  / migrate time (no core changes).
- The app registers an `override_doctype_class` hook on `Auto Repeat` that
  extends the controller with `validate_field_overrides()` and
  `apply_field_overrides()` — invoked from a customised `update_doc()` after
  `set_auto_repeat_period()`.
- Form-side behaviour is loaded via `doctype_js`.

## Uninstall

```bash
bench --site <sitename> uninstall-app auto_repeat_field_overrides
```

The custom field is removed by the `before_uninstall` hook.
