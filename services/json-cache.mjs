import {readFile, writeFile} from 'node:fs/promises';
import {promisify} from 'node:util';
import {gzip, gunzip} from 'node:zlib';

// Use the Node worker pool for compression so live clients can still receive
// updates during historical downloads. Keep existing .json.gz files readable.
const compress = promisify(gzip);
const decompress = promisify(gunzip);

export async function readCachedJSON(file) {
  return JSON.parse(await decompress(await readFile(file)));
}

export async function writeCachedJSON(file, data) {
  await writeFile(file, await compress(JSON.stringify(data)));
}
