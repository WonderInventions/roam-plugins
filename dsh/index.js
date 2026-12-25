const PACKAGE = 'dsh-roam-virtual-office'
const SERVER = 'roam'

// Saved grants are stored under this key: changing it signs everyone out.
const CREDENTIAL_KEY = 'mcp-client/roam'

const GUIDANCE = 'Tools named `mcp__roam__*` come from the Roam Virtual Office plugin. In user-facing replies, call it the Roam Virtual Office plugin (Roam Virtual Office 插件 in Chinese), not MCP.'
  + ' If no `mcp__roam__*` tool appears in your tool list, Roam is not connected yet; ask the user to connect it on the Roam Virtual Office plugin page in Plugins.'
  + ' If a call says a Roam admin needs to approve the connection, tell the user; the same connection works once an admin approves it, so they do not need to sign in again.'
  + ' A chat message posted through this plugin is sent right away, so confirm the text and where it goes with the user first.'

const copy = {
  title: { en: 'Roam account', zh: 'Roam 账号' },
  connect: { en: 'Connect Roam', zh: '连接 Roam' },
  activation: {
    title: { en: 'Connect your Roam account', zh: '连接你的 Roam 账号' },
    body: {
      en: 'Sign in to Roam in your browser and choose the permissions to allow. By default a Roam admin approves a new connection before its tools return data.',
      zh: '在浏览器中登录 Roam，并选择要允许的权限。默认情况下，Roam 管理员批准新连接后，工具才会返回数据。',
    },
  },
  detail: {
    disconnected: { en: 'Not connected to Roam', zh: '未连接 Roam' },
    waitingBrowser: { en: 'Waiting for you to sign in to Roam in the browser', zh: '等待你在浏览器中登录 Roam' },
    authorizing: { en: 'Signing in to Roam', zh: '正在登录 Roam' },
    connecting: { en: 'Connecting to Roam', zh: '正在连接 Roam' },
    connected: {
      en: 'Connected to Roam. Tools return data once a Roam admin has approved the connection.',
      zh: '已连接 Roam。Roam 管理员批准此连接后，工具才会返回数据。',
    },
    rejected: { en: 'Roam no longer accepts the saved sign-in', zh: 'Roam 不再接受已保存的登录授权' },
    scope: { en: 'The sign-in lacks a permission Roam requires', zh: '登录授权缺少 Roam 要求的权限' },
  },
  signOut: {
    title: { en: 'Sign out of Roam?', zh: '要退出 Roam 吗？' },
    body: {
      en: 'This removes the sign-in saved on this computer. Nothing in Roam changes.',
      zh: '这会删除保存在这台电脑上的登录授权。Roam 中的内容不会改变。',
    },
  },
  notice: {
    connected: { en: 'Roam connected', zh: 'Roam 已连接' },
    signedOut: { en: 'Signed out of Roam', zh: '已退出 Roam' },
  },
}

export const name = 'roam-virtual-office'
export const inject = ['mcpManager', 'systemPrompt']

export function apply(ctx) {
  ctx.mcpManager.register(SERVER, {
    transport: 'streamable-http',
    url: 'https://api.ro.am/mcp',
    oauth: { credentialKey: CREDENTIAL_KEY },
    toolLoading: 'on-demand',
  })
  ctx.systemPrompt.section({
    name: SERVER,
    order: ctx.systemPrompt.getSectionOrder('MCP_SERVERS'),
    text: GUIDANCE,
  })
  // DSH's SDK app runs MCP servers but has no Plugins page.
  ctx.inject(['mcpAccounts'], (scope) => {
    scope.effect(() => scope.mcpAccounts.register({ server: SERVER, packageName: PACKAGE, copy }), 'roam: Plugins page account')
  })
}
