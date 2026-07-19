"""Integration tier (§7.3: against the built artifact, not source
directly). Documented divergence from the JS side (report.md has the
full reasoning): Python has no transpile/bundle step that produces a
meaningfully different "built" file the way esbuild's dist/index.js
differs from src/index.js - the installed package *is* the source,
editable or not. The real distinction kept here instead: this tier only
calls the public API re-exported from demo_module_a/__init__.py, the
same contract a real external consumer of the installed package gets,
never reaching into a submodule's internals the way a unit test may."""

from demo_module_a import create_descriptor_from_a, create_message_from_a, foo


def test_module_a_public_api_via_installed_package():
    assert create_message_from_a() == "message from module-a"
    assert foo() == "foo() from module-a"
    assert create_descriptor_from_a() == {"module": "a", "message": "message from module-a"}
