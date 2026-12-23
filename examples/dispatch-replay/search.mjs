import { spawn } from 'node:child_process';
import { createInterface } from 'node:readline';
import { fileURLToPath } from 'node:url';

export async function search(config, queries) {
  const bin = fileURLToPath(new URL('../bin/knolo-mcp.mjs', import.meta.resolve('@knolo/mcp')));
  const server = spawn(process.execPath, [bin, '--config', config], {
    stdio: ['pipe','pipe','inherit'], timeout: 30000
  });
  const lines = createInterface({ input: server.stdout })[Symbol.asyncIterator]();
  let nextId = 0;
  function send(message) {
    server.stdin.write(JSON.stringify({jsonrpc: '2.0', ...message}) + '\n');
  }
  async function call(method, params) {
    const id = ++nextId;
    send({id, method, params});
    for (;;) {
      const line = await lines.next();
      if (line.done) throw new Error('Server disconnected during ' + method);
      const response = JSON.parse(line.value);
      if (response.id !== id) continue;
      if (response.error || response.result.isError) throw new Error(JSON.stringify(response));
      return response.result;
    }
  }
  try {
    await call('initialize', { protocolVersion:'2025-11-25', capabilities:{},
      clientInfo:{name:'dispatch-history',version:'1.0.0'} });
    send({method:'notifications/initialized'});
    const records = [];
    for (const query of queries) {
      const result = await call('tools/call', {
        name:'knolo_search', arguments:{query, imageId:'files'}
      });
      records.push(result.structuredContent ?? JSON.parse(result.content[0].text));
    }
    return records;
  } finally {
    server.stdin.end();
  }
}
