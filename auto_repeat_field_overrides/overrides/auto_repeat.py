import re

import frappe
from frappe import _
from frappe.automation.doctype.auto_repeat.auto_repeat import AutoRepeat
from frappe.utils import (
	add_days,
	add_months,
	add_to_date,
	add_years,
	getdate,
	today,
)
from frappe.utils.jinja import validate_template

DATE_FIELDTYPES = ("Date", "Datetime")
RELATIVE_OFFSET_PATTERN = re.compile(
	r"^\s*([+-]?\d+)\s*(day|days|week|weeks|month|months|year|years)\s*$",
	re.IGNORECASE,
)


class CustomAutoRepeat(AutoRepeat):
	def validate(self):
		super().validate()
		self.validate_field_overrides()

	def validate_field_overrides(self):
		field_overrides = self.get("field_overrides") or []
		if not field_overrides:
			return

		ref_meta = frappe.get_meta(self.reference_doctype)
		seen = set()
		for row in field_overrides:
			if not row.field:
				continue
			if row.field in seen:
				frappe.throw(
					_("Field {0} has been overridden more than once in row {1}.").format(
						frappe.bold(row.field), row.idx
					)
				)
			seen.add(row.field)

			df = ref_meta.get_field(row.field)
			if not df:
				frappe.throw(
					_("Field {0} in row {1} does not exist on {2}.").format(
						frappe.bold(row.field), row.idx, self.reference_doctype
					)
				)
			if df.fieldtype in ("Table", "Table MultiSelect"):
				frappe.throw(
					_("Child table fields cannot be overridden (row {0}: {1}).").format(
						row.idx, frappe.bold(row.field)
					)
				)

			value = row.value or ""
			if df.fieldtype in DATE_FIELDTYPES and RELATIVE_OFFSET_PATTERN.match(value):
				continue
			validate_template(value)

	def update_doc(self, new_doc, reference_doc):
		new_doc.docstatus = 0
		if new_doc.meta.get_field("set_posting_time"):
			new_doc.set("set_posting_time", 1)

		if new_doc.meta.get_field("auto_repeat"):
			new_doc.set("auto_repeat", self.name)

		for fieldname in [
			"naming_series",
			"ignore_pricing_rule",
			"posting_time",
			"select_print_heading",
			"user_remark",
			"remarks",
			"owner",
		]:
			if new_doc.meta.get_field(fieldname):
				new_doc.set(fieldname, reference_doc.get(fieldname))

		for data in new_doc.meta.fields:
			if data.fieldtype == "Date" and data.reqd:
				new_doc.set(data.fieldname, self.next_schedule_date)

		self.set_auto_repeat_period(new_doc)

		self.apply_field_overrides(new_doc, reference_doc)

		auto_repeat_doc = frappe.get_doc("Auto Repeat", self.name)

		new_doc.run_method(
			"on_recurring", reference_doc=reference_doc, auto_repeat_doc=auto_repeat_doc
		)

	def apply_field_overrides(self, new_doc, reference_doc):
		field_overrides = self.get("field_overrides") or []
		if not field_overrides:
			return

		for row in field_overrides:
			if not row.field:
				continue

			df = new_doc.meta.get_field(row.field)
			if not df:
				continue

			value = self.resolve_override_value(row, df, new_doc, reference_doc)
			new_doc.set(row.field, value)

	def resolve_override_value(self, row, df, new_doc, reference_doc):
		raw_value = row.value or ""

		if df.fieldtype in DATE_FIELDTYPES:
			match = RELATIVE_OFFSET_PATTERN.match(raw_value)
			if match:
				offset = int(match.group(1))
				unit = match.group(2).lower().rstrip("s")
				base_date = getdate(self.next_schedule_date or today())
				return add_to_date(base_date, **{f"{unit}s": offset})

		if "{" in raw_value:
			return frappe.render_template(
				raw_value,
				{
					"doc": new_doc,
					"source": reference_doc,
					"auto_repeat": self,
					"next_schedule_date": getdate(self.next_schedule_date or today()),
					"today": getdate(today()),
					"add_days": add_days,
					"add_months": add_months,
					"add_years": add_years,
					"add_to_date": add_to_date,
				},
			)

		return raw_value
