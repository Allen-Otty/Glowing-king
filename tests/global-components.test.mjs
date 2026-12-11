import test from 'node:test'
import assert from 'node:assert/strict'
import {normalizeComponents} from '../src/globalComponents.ts'
const value={header:'compact',footer:'light',menu:[['Contact','/contact'],['Catalogue','/shop']],footer_menu:[['Home','/']]}
test('valid global component configuration preserves WhatsApp routes',()=>assert.deepEqual(normalizeComponents(value),value))
test('invalid navigation and styles fall back to original layout',()=>{
 for(const menu of [[['Bad','javascript:alert(1)']],[['Admin','/admin']],[['A','/'],['B','/']]])assert.equal(normalizeComponents({...value,menu}),undefined)
 assert.equal(normalizeComponents({...value,header:'unknown'}),undefined)
 assert.equal(normalizeComponents({}),undefined)
})
