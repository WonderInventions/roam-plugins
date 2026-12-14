# Privacy Policy

This policy covers the Roam Virtual Office plugin for Dify. Roam's own handling of your data is
covered by Roam's privacy policy: https://ro.am/privacy

## What the plugin collects

The plugin itself does not collect, store or log any user data. It keeps nothing between calls and
writes no logs of its own.

## What the plugin sends, and where

- **Your Roam personal access token.** You enter it in Dify, which stores it encrypted as a secret
  credential. The plugin sends it only to Roam, in the `Authorization` header of each request to
  `https://api.ro.am/mcp`.
- **Tool inputs.** Search text, dates, meeting and chat IDs, and the text of messages you post are
  sent to Roam over HTTPS to run the tool you called.
- **Tool results.** Roam returns meeting summaries, action items, transcripts, chat messages and the
  names and IDs of people in them. The plugin passes these back to your Dify app unchanged.

The plugin contacts no other service. It does not send data to Dify's developers, to Roam's
developers outside the Roam API, or to any analytics or advertising service.

## Data in your Dify workspace

Results returned to Dify can include personal data from your Roam workspace, such as names, email
addresses, meeting transcripts and messages. Your Dify workspace settings decide how long Dify keeps
workflow runs and conversation logs, and which model providers receive tool results when an LLM
reads them.

## Your controls

- Grant the token only the scopes you need, and revoke it in Roam under User Settings > Developer
  to stop all access.
- Remove the plugin's authorization in Dify to delete the stored token.
- Roam admins can approve, reject or disable AI assistant connections for the workspace.

## Contact

Privacy questions: privacy@ro.am. Plugin questions: developer@ro.am.
