import test from 'node:test'
import assert from 'node:assert/strict'
import {normalizeDesign,designVariables,designDefaults} from '../src/designTokens.ts'
test('valid design tokens become safe CSS values',()=>{
 const css=designVariables({heading_font:'Georgia',body_size:18,card_columns:4})
 assert.equal(css['--studio-heading-font'],'Georgia, serif')
 assert.equal(css['--studio-body-size'],'18px')
 assert.equal(css['--studio-card-columns'],'4')
})
test('invalid or injected style values revert to safe defaults',()=>{
 const result=normalizeDesign({heading_font:'url(evil)',body_size:999,card_columns:'4',unknown:'secret'})
 assert.deepEqual(result,designDefaults)
})
test('default design tokens are stable for older CMS records',()=>{
 assert.deepEqual(normalizeDesign(undefined),designDefaults)
})
