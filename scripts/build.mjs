import {spawnSync} from 'node:child_process';

const configuredPython = process.env.PYTHON?.trim();
const candidates = configuredPython
  ? [[configuredPython, []]]
  : process.platform === 'win32'
    ? [['python', []], ['py', ['-3']]]
    : [['python3', []], ['python', []]];

for (const [command, prefixArguments] of candidates) {
  const result = spawnSync(command, [...prefixArguments, 'build.py'], {stdio: 'inherit'});
  if (!result.error) process.exit(result.status ?? 1);
  if (result.error.code !== 'ENOENT') throw result.error;
}

throw new Error('Python 3 was not found. Set the PYTHON environment variable.');
