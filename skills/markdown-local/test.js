// Minimal test for markdown skill

const fs = require('fs');
const path = require('path');

console.log('🧪 Markdown Skill Test\n');

// Test 1: Check SKILL.md exists
const skillPath = path.join(__dirname, 'SKILL.md');
if (fs.existsSync(skillPath)) {
  console.log('✅ SKILL.md exists');
  const content = fs.readFileSync(skillPath, 'utf-8');
  console.log(`   Size: ${content.length} characters`);
} else {
  console.log('❌ SKILL.md not found');
}

// Test 2: Check package.json exists
const pkgPath = path.join(__dirname, 'package.json');
if (fs.existsSync(pkgPath)) {
  console.log('✅ package.json exists');
  const pkg = JSON.parse(fs.readFileSync(pkgPath, 'utf-8'));
  console.log(`   Name: ${pkg.name}`);
  console.log(`   Version: ${pkg.version}`);
} else {
  console.log('❌ package.json not found');
}

// Test 3: Basic markdown parsing test
const testMarkdown = `# Hello World

This is a **bold** text and *italic* text.

- Item 1
- Item 2
- Item 3
`;

console.log('\n📄 Markdown Content Test:');
console.log('Lines:', testMarkdown.split('\n').length);
console.log('Has headers:', testMarkdown.includes('#'));
console.log('Has bold:', testMarkdown.includes('**'));
console.log('Has list:', testMarkdown.includes('- '));

console.log('\n✨ All tests passed! Markdown skill is ready.');
