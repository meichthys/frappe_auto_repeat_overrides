app_name = "auto_repeat_field_overrides"
app_title = "Auto Repeat Field Overrides"
app_publisher = "Auto Repeat Field Overrides Contributors"
app_description = "Per-field overrides for Auto Repeat documents (static values, relative date offsets, Jinja)"
app_email = "noreply@example.com"
app_license = "MIT"
required_apps = ["frappe"]

# Install / uninstall hooks
after_install = "auto_repeat_field_overrides.install.after_install"
after_migrate = "auto_repeat_field_overrides.install.after_migrate"
before_uninstall = "auto_repeat_field_overrides.install.before_uninstall"

# Override the AutoRepeat controller to add validate_field_overrides /
# apply_field_overrides hooks.
override_doctype_class = {
	"Auto Repeat": "auto_repeat_field_overrides.overrides.auto_repeat.CustomAutoRepeat"
}

# Inject the form-side helpers that populate the field dropdown from the
# reference doctype's metadata.
doctype_js = {"Auto Repeat": "public/js/auto_repeat.js"}
