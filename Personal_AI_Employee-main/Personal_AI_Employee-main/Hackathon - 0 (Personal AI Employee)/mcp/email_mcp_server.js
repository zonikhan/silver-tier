#!/usr/bin/env node
/**
 * Email MCP Server - Node.js server for sending emails via MCP protocol.
 */

const net = require('net');
const readline = require('readline');
const fs = require('fs');
const path = require('path');

const config = {
  smtpHost: process.env.SMTP_HOST || 'smtp.gmail.com',
  smtpPort: parseInt(process.env.SMTP_PORT, 10) || 587,
  smtpUser: process.env.SMTP_USER || '',
  smtpPass: process.env.SMTP_PASS || '',
  vaultPath: process.env.VAULT_PATH || './AI_Employee_Vault'
};

const sentEmails = [];
const emailTemplates = new Map();

function initializeTemplates() {
  emailTemplates.set('default', {
    subject: 'Re: {original_subject}',
    body: `Dear {name},\n\nThank you for your message. {acknowledgment}\n\n{main_response}\n\nBest regards,\n{sender_name}`
  });
  emailTemplates.set('professional', {
    subject: 'Re: {original_subject}',
    body: `Dear {name},\n\nI hope this email finds you well.\n\n{main_response}\n\nBest regards,\n{sender_name}`
  });
}

async function sendEmailSmtp(to, subject, body, options = {}) {
  const { from = config.smtpUser } = options;
  
  if (!config.smtpUser || !config.smtpPass) {
    throw new Error('SMTP credentials not configured. Set SMTP_USER and SMTP_PASS.');
  }

  return new Promise((resolve, reject) => {
    const client = new net.Socket();
    let step = 0;
    let responseBuffer = '';
    let timeoutHandle = null;

    const cleanup = () => {
      if (timeoutHandle) clearTimeout(timeoutHandle);
      client.destroy();
    };

    timeoutHandle = setTimeout(() => {
      cleanup();
      reject(new Error('SMTP connection timeout'));
    }, 30000);

    client.on('data', (data) => {
      responseBuffer += data.toString();
      const lines = responseBuffer.split('\r\n');
      const lastLine = lines[lines.length - 2] || '';
      const codeMatch = lastLine.match(/^(\d{3})/);

      if (!codeMatch) return;
      const code = parseInt(codeMatch[1], 10);

      switch (step) {
        case 0:
          if (code === 220) { step = 1; client.write(`EHLO ${config.smtpHost}\r\n`); }
          break;
        case 1:
          if (code === 250) { step = 2; client.write('AUTH LOGIN\r\n'); }
          break;
        case 2:
          if (code === 334) { step = 3; client.write(Buffer.from(config.smtpUser).toString('base64') + '\r\n'); }
          break;
        case 3:
          if (code === 334) { step = 4; client.write(Buffer.from(config.smtpPass).toString('base64') + '\r\n'); }
          break;
        case 4:
          if (code === 235) { step = 5; client.write(`MAIL FROM:<${from}>\r\n`); }
          break;
        case 5:
          if (code === 250) { step = 6; client.write(`RCPT TO:<${to}>\r\n`); }
          break;
        case 6:
          if (code === 250) {
            step = 7;
            const headers = [`From: ${from}`, `To: ${to}`, `Subject: ${subject}`, 'MIME-Version: 1.0', 'Content-Type: text/plain; charset=UTF-8'].join('\r\n');
            client.write('DATA\r\n');
            step = 8;
          }
          break;
        case 8:
          if (code === 354) {
            step = 9;
            client.write(`${headers}\r\n\r\n${body}\r\n.\r\n`);
          }
          break;
        case 9:
          if (code === 250) {
            step = 10;
            client.write('QUIT\r\n');
          }
          break;
        case 10:
          cleanup();
          resolve({ success: true, messageId: `msg_${Date.now()}`, timestamp: new Date().toISOString() });
          break;
      }
    });

    client.on('error', (err) => { cleanup(); reject(err); });
    client.connect(config.smtpPort, config.smtpHost);
  });
}

function logEmail(to, subject, body, result) {
  const logsDir = path.join(config.vaultPath, 'Logs');
  const timestamp = new Date().toISOString().replace(/[:.]/g, '-');
  const filename = `email_${timestamp}.md`;
  const logContent = `---
type: sent_email
to: ${to}
subject: ${subject}
timestamp: ${new Date().toISOString()}
status: ${result.success ? 'sent' : 'failed'}
---

# 📧 Sent Email Log
- **To**: ${to}
- **Subject**: ${subject}
- **Status**: ${result.success ? '✅ Sent' : '❌ Failed'}

---
*Logged by Email MCP Server v0.2*
`;
  try {
    fs.writeFileSync(path.join(logsDir, filename), logContent, 'utf-8');
    sentEmails.push({ to, subject, timestamp: new Date().toISOString(), status: result.success ? 'sent' : 'failed' });
  } catch (err) {
    console.error('Failed to log email:', err);
  }
}

const tools = {
  send_email: {
    description: 'Send an email via SMTP',
    inputSchema: {
      type: 'object',
      properties: {
        to: { type: 'string', description: 'Recipient email' },
        subject: { type: 'string', description: 'Subject' },
        body: { type: 'string', description: 'Body content' },
        template: { type: 'string', enum: ['default', 'professional'] }
      },
      required: ['to', 'subject', 'body']
    }
  },
  list_templates: { description: 'List email templates', inputSchema: { type: 'object', properties: {} } },
  get_sent_emails: { description: 'Get sent emails list', inputSchema: { type: 'object', properties: { limit: { type: 'number' } } } },
  test_connection: { description: 'Test SMTP connection', inputSchema: { type: 'object', properties: {} } }
};

async function handleToolCall(name, args) {
  console.error(`[Email MCP] Tool: ${name}`);
  switch (name) {
    case 'send_email': {
      let { to, subject, body, template } = args;
      if (template && emailTemplates.has(template)) {
        const tmpl = emailTemplates.get(template);
        body = tmpl.body.replace('{name}', args.name || '').replace('{main_response}', body);
      }
      try {
        const result = await sendEmailSmtp(to, subject, body, args);
        logEmail(to, subject, body, result);
        return { content: [{ type: 'text', text: `✅ Email sent to ${to}` }] };
      } catch (error) {
        logEmail(to, subject, body, { success: false, error: error.message });
        return { content: [{ type: 'text', text: `❌ Failed: ${error.message}` }] };
      }
    }
    case 'list_templates':
      return { content: [{ type: 'text', text: 'Templates: default, professional' }] };
    case 'get_sent_emails':
      return { content: [{ type: 'text', text: `Sent emails: ${sentEmails.length}` }] };
    case 'test_connection':
      return { content: [{ type: 'text', text: `SMTP: ${config.smtpHost}:${config.smtpPort}` }] };
    default:
      return { content: [{ type: 'text', text: `Unknown tool: ${name}` }] };
  }
}

async function handleRequest(request) {
  const { jsonrpc, id, method, params } = request;
  if (jsonrpc !== '2.0') {
    return { jsonrpc: '2.0', id: null, error: { code: -32600, message: 'Invalid Request' } };
  }
  try {
    switch (method) {
      case 'initialize':
        return { jsonrpc: '2.0', id, result: { protocolVersion: '2024-11-05', capabilities: { tools: {} }, serverInfo: { name: 'email-mcp-server', version: '0.2.0' } } };
      case 'tools/list':
        return { jsonrpc: '2.0', id, result: { tools: Object.entries(tools).map(([name, tool]) => ({ name, description: tool.description, inputSchema: tool.inputSchema })) } };
      case 'tools/call':
        return { jsonrpc: '2.0', id, result: await handleToolCall(params.name, params.arguments || {}) };
      case 'ping':
        return { jsonrpc: '2.0', id, result: {} };
      default:
        return { jsonrpc: '2.0', id, error: { code: -32601, message: `Method not found: ${method}` } };
    }
  } catch (error) {
    return { jsonrpc: '2.0', id, error: { code: -32603, message: `Internal error: ${error.message}` } };
  }
}

async function main() {
  console.error('[Email MCP] Starting Email MCP Server v0.2.0');
  console.error(`[Email MCP] SMTP: ${config.smtpHost}:${config.smtpPort}`);
  console.error(`[Email MCP] User: ${config.smtpUser || '(not configured)'}`);
  
  initializeTemplates();
  
  const rl = readline.createInterface({ input: process.stdin, output: process.stdout, terminal: false });
  rl.on('line', async (line) => {
    try {
      const request = JSON.parse(line);
      console.error(`[Email MCP] Received: ${request.method || 'unknown'}`);
      const response = await handleRequest(request);
      console.log(JSON.stringify(response));
    } catch (error) {
      console.error(`[Email MCP] Parse error: ${error.message}`);
    }
  });
  rl.on('close', () => { console.error('[Email MCP] Shutting down...'); process.exit(0); });
  console.error('[Email MCP] Server ready (stdio mode)');
}

main().catch((error) => { console.error('[Email MCP] Fatal:', error); process.exit(1); });
