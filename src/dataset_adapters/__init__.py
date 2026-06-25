from .base_adapter import BaseDatasetAdapter, STANDARD_EVENT_SCHEMA
from .cicids_adapter import CICIDSAdapter
from .cicids2017_full_adapter import CICIDS2017FullAdapter
from .cloudflare_adapter import CloudflareFirewallAdapter
from .linux_auth_adapter import LinuxAuthLogAdapter
from .nginx_adapter import NginxAccessLogAdapter
from .sample_adapter import SampleLogAdapter
from .splunk_adapter import SplunkExportAdapter
from .splunk_xml_event_adapter import SplunkXmlEventAdapter
from .wazuh_adapter import WazuhAlertAdapter
from .windows_event_adapter import WindowsSecurityEventAdapter
from .windows_firewall_adapter import WindowsFirewallManagementAdapter, WindowsFirewallPacketLogAdapter


ADAPTERS = {
    "sample": SampleLogAdapter,
    "cicids": CICIDSAdapter,
    "cicids2017": CICIDS2017FullAdapter,
    "cloudflare": CloudflareFirewallAdapter,
    "linux_auth": LinuxAuthLogAdapter,
    "nginx": NginxAccessLogAdapter,
    "splunk": SplunkExportAdapter,
    "wazuh": WazuhAlertAdapter,
    "windows_event": WindowsSecurityEventAdapter,
    "windows_firewall_management": WindowsFirewallManagementAdapter,
    "windows_firewall_packet": WindowsFirewallPacketLogAdapter,
}

__all__ = [
    "ADAPTERS",
    "BaseDatasetAdapter",
    "CICIDSAdapter",
    "CICIDS2017FullAdapter",
    "CloudflareFirewallAdapter",
    "LinuxAuthLogAdapter",
    "NginxAccessLogAdapter",
    "SplunkExportAdapter",
    "SplunkXmlEventAdapter",
    "STANDARD_EVENT_SCHEMA",
    "SampleLogAdapter",
    "WazuhAlertAdapter",
    "WindowsSecurityEventAdapter",
    "WindowsFirewallManagementAdapter",
    "WindowsFirewallPacketLogAdapter",
]
