import frappe
from frappe.custom.doctype.custom_field.custom_field import create_custom_fields


CUSTOM_FIELDS = {
	"Auto Repeat": [
		{
			"fieldname": "field_overrides_section",
			"label": "Field Overrides",
			"fieldtype": "Section Break",
			"insert_after": "repeat_on_days",
		},
		{
			"fieldname": "field_overrides",
			"label": "Field Overrides",
			"fieldtype": "Table",
			"options": "Auto Repeat Field Override",
			"insert_after": "field_overrides_section",
			"description": (
				"Specify fields of the source document whose values should be changed in the new document.<br><br>"
				"<b>Examples:</b>"
				"<ul>"
				"<li><b>Date offsets</b> (Date/Datetime fields): <code>+7 days</code>, <code>+1 months</code>, <code>+1 years</code>, <code>-3 days</code> &mdash; relative to the next schedule date.</li>"
				"<li><b>Static values</b>: <code>Open</code>, <code>1</code>, <code>user@example.com</code>.</li>"
				"<li><b>Jinja</b>: <code>{{ source.subject }} ({{ next_schedule_date }})</code>, <code>{{ add_days(next_schedule_date, 14) }}</code>.</li>"
				"</ul>"
				"Jinja context: <code>doc</code> (new), <code>source</code> (original), <code>next_schedule_date</code>, "
				"<code>today</code>, and <code>add_days</code> / <code>add_months</code> / <code>add_years</code> / <code>add_to_date</code>."
			),
		},
	]
}


def after_install():
	create_custom_fields(CUSTOM_FIELDS, ignore_validate=True)


def after_migrate():
	create_custom_fields(CUSTOM_FIELDS, ignore_validate=True)


def before_uninstall():
	for doctype, fields in CUSTOM_FIELDS.items():
		for field in fields:
			name = f"{doctype}-{field['fieldname']}"
			if frappe.db.exists("Custom Field", name):
				frappe.delete_doc("Custom Field", name, ignore_permissions=True)
	frappe.db.commit()
