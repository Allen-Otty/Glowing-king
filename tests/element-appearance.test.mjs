import test from 'node:test'
import assert from 'node:assert/strict'
import {elementStyle} from '../src/elementAppearance.ts'
test('responsive overrides remain independent',()=>assert.deepEqual(elementStyle({elements:{button:{desktop:{width:220,weight:600},mobile:{width:150,hoverBackground:'#578344'}}}},'button'),{'--el-desktop-width':'220px','--el-desktop-font-weight':'600','--el-mobile-width':'150px','--el-mobile-hover-background':'#578344'}))
test('unsafe and out of range tokens rejected',()=>assert.deepEqual(elementStyle({elements:{button:{desktop:{background:'url(evil)',width:9000,weight:true,font:'arbitrary',unknown:'value'}}}},'button'),{}))
test('legacy appearance is unchanged',()=>assert.deepEqual(elementStyle({size:40},'heading'),{}))
