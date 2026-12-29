const fs = require('fs');
const data = JSON.parse(fs.readFileSync('eslint.json', 'utf8'));
const errors = data.filter(d => d.errorCount > 0 || d.warningCount > 0);
errors.forEach(e => {
  console.log(e.filePath);
  e.messages.forEach(m => console.log('  ' + m.line + ':' + m.column + ' ' + m.message + ' [' + m.ruleId + ']'));
});
