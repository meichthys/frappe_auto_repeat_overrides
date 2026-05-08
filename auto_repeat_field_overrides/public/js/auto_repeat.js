frappe.ui.form.on("Auto Repeat", {
	refresh(frm) {
		frm.trigger("set_field_override_options");
	},

	reference_doctype(frm) {
		if (frm.fields_dict.field_overrides) {
			frm.clear_table("field_overrides");
			frm.refresh_field("field_overrides");
		}
		frm.trigger("set_field_override_options");
	},

	field_overrides_add(frm) {
		frm.trigger("set_field_override_options");
	},

	set_field_override_options(frm) {
		if (!frm.doc.reference_doctype || !frm.fields_dict.field_overrides) return;
		frappe.model.with_doctype(frm.doc.reference_doctype, () => {
			const options = [""];
			frappe.get_meta(frm.doc.reference_doctype).fields.forEach((df) => {
				if (frappe.model.no_value_type.includes(df.fieldtype)) return;
				if (df.fieldtype === "Read Only") return;
				if (df.read_only || df.is_virtual) return;
				options.push({ label: df.label || df.fieldname, value: df.fieldname });
			});
			frm.fields_dict.field_overrides.grid.update_docfield_property(
				"field",
				"options",
				options
			);
		});
	},
});

frappe.ui.form.on("Auto Repeat Field Override", {
	form_render(frm) {
		frm.trigger("set_field_override_options");
	},
});
