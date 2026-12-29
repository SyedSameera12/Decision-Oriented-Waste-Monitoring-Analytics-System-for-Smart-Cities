import { loadESLint } from "eslint";

async function main() {
  const ESLint = await loadESLint();
  const eslint = new ESLint();
  const results = await eslint.lintFiles(["."]);

  let totalErrors = 0;
  results.forEach(result => {
    if (result.errorCount > 0 || result.warningCount > 0) {
      console.log(`\nFILE: ${result.filePath}`);
      result.messages.forEach(msg => {
        console.log(`  L${msg.line}:${msg.column} [${msg.severity === 2 ? 'ERROR' : 'WARN'}] ${msg.message} (${msg.ruleId})`);
      });
      totalErrors += result.errorCount + result.warningCount;
    }
  });
  console.log(`\nTOTAL_ISSUES: ${totalErrors}`);
}
main().catch(console.error);
