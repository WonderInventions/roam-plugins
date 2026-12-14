from typing import Any

from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError

from roam_mcp import RoamError, call_tool


class RoamProvider(ToolProvider):
    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        # token_info needs no scope, so it checks the token without reading any data.
        try:
            call_tool(credentials.get("access_token", ""), "token_info", {})
        except RoamError as error:
            raise ToolProviderCredentialValidationError(str(error)) from None
