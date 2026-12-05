// Git credential helper for https://github.com.
// Reads the DSH credential center at runtime; the secret is never logged,
// never placed on a command line, and never written into the repository.

const fs = require("fs");
const os = require("os");
const path = require("path");

function main() {
  const operation = process.argv[2] || "";
  if (operation !== "get") {
    process.exit(0);
  }

  const request = fs.readFileSync(0, "utf8");
  let targetHost = "";
  for (const line of request.split(/\r?\n/)) {
    const match = line.match(/^host=(.+)$/);
    if (match) {
      targetHost = match[1].trim();
    }
  }
  if (targetHost !== "github.com") {
    process.exit(0);
  }

  const credPath = path.join(os.homedir(), ".dsh", ".credentials.yaml");
  if (!fs.existsSync(credPath)) {
    process.exit(1);
  }

  const content = fs.readFileSync(credPath, "utf8");
  let token = null;
  for (const line of content.split(/\r?\n/)) {
    const match = line.match(/^\s*GITHUB_TOKEN\s*:\s*(.+?)\s*$/);
    if (match) {
      let value = match[1].trim();
      if (
        (value.startsWith('"') && value.endsWith('"')) ||
        (value.startsWith("'") && value.endsWith("'"))
      ) {
        value = value.slice(1, -1);
      }
      if (value && !value.startsWith("${")) {
        token = value;
      }
    }
  }
  if (!token) {
    process.exit(1);
  }

  process.stdout.write("username=bingcx555\n");
  process.stdout.write(`password=${token}\n`);
  process.exit(0);
}

main();
