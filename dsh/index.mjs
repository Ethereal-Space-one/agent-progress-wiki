import { fileURLToPath } from 'node:url';
import { FileSystemSkillProvider } from '@deepseek-ai/dsh-skill-filesystem';

export const name = 'agent-progress-wiki-dsh';
export const inject = ['skills'];

export function apply(ctx) {
  const packagedSkills = fileURLToPath(new URL('../skills/', import.meta.url));
  ctx.skills.registerProvider(control => new FileSystemSkillProvider(ctx, control, {
    providerName: name,
    includeDefaultRoots: false,
    bundledSkillDir: packagedSkills,
    watch: false,
  }));
}
