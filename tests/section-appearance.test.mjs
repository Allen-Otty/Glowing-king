import test from 'node:test'
import assert from 'node:assert/strict'
import {sectionStyle} from '../src/sectionAppearance.ts'
test('safe section tokens render CSS variables',()=>assert.deepEqual(sectionStyle({font:'Georgia',size:40,columns:3}),{'--block-font':'Georgia','--block-size':'40px','--block-columns':'3'}))
test('unsafe CSS and unknown values are rejected',()=>assert.deepEqual(sectionStyle({font:'url(evil)',size:999,columns:'3',unknown:'x'}),{}))
test('existing sections retain styles by default',()=>assert.deepEqual(sectionStyle(undefined),{}))
