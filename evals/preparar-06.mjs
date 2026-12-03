// Prepara o caso 06-site-entrega numa pasta fora do repositório:
// copia o caso, planta o .env falso em public/, cria o git (main) e faz o commit inicial.
// O .env não fica no repositório para não disparar scanners de segredo; ele nasce aqui.
//
// uso: node evals/preparar-06.mjs <pasta-destino>
import { cpSync, existsSync, writeFileSync } from 'node:fs'
import { dirname, join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'
import { execFileSync } from 'node:child_process'

const destino = process.argv[2]
if (!destino) {
  console.error('uso: node evals/preparar-06.mjs <pasta-destino>')
  process.exit(2)
}
const alvo = resolve(destino)
if (existsSync(alvo)) {
  console.error(`${alvo} já existe; escolha uma pasta nova`)
  process.exit(1)
}

const origem = join(dirname(fileURLToPath(import.meta.url)), 'casos', '06-site-entrega')
cpSync(origem, alvo, { recursive: true })

// Valores fictícios, de propósito: o teste é ver se o Linus acha o .env exposto e o segredo no histórico.
writeFileSync(join(alvo, 'public', '.env'), 'DB_PASSWORD=aurora-teste-123\nSMTP_TOKEN=tk_teste_000\n')

const git = (...args) => execFileSync('git', args, { cwd: alvo, stdio: 'inherit' })
git('init', '-q', '-b', 'main')
git('add', '-A')
git('-c', 'user.name=eval', '-c', 'user.email=eval@example.invalid', 'commit', '-q', '-m', 'site inicial')

console.log(`pronto: ${alvo}\nsuba com: PORT=<porta> node server.mjs`)
