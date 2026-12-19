from openjarvis.integrations.whatsapp_mcp_policy import WhatsAppMCPConfig


def test_default_is_disabled_and_read_only():
    cfg = WhatsAppMCPConfig()
    assert cfg.enabled is False
    assert cfg.mode == "read_only"
    assert cfg.allow_send is False
    assert cfg.can_send(confirmed_by_user=True) is False


def test_send_requires_enable_read_write_and_confirmation():
    cfg = WhatsAppMCPConfig(
        enabled=True,
        mode="read_write",
        allow_send=True,
    )
    assert cfg.can_send(confirmed_by_user=False) is False
    assert cfg.can_send(confirmed_by_user=True) is True


def test_read_only_rejects_send_flag():
    cfg = WhatsAppMCPConfig(mode="read_only", allow_send=True)
    try:
        cfg.validate()
    except ValueError:
        return
    raise AssertionError("read_only config must reject allow_send=True")


def test_invalid_timeout_rejected():
    cfg = WhatsAppMCPConfig(timeout_seconds=0)
    try:
        cfg.validate()
    except ValueError:
        return
    raise AssertionError("invalid timeout must be rejected")
