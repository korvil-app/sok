# navegacao — sok (v2 frente1, offline principal)

Base de codigo aberto: Playwright (Microsoft, Apache-2.0) no servidor/PC. Credito/licenca em `CREDITOS-E-LICENCAS.md`; biblioteca nao copiada.

## Executa offline agora (sem internet, sem API)
analisar HTML local (titulo, texto, links), normalizar URLs e fila de navegacao — sem API; abrir pagina permitida no navegador.

## O que exige download/internet/modelo
Playwright NAO roda dentro da pagina do celular: exige servidor/PC com Node, instalar o pacote (npm) e baixar o navegador do Playwright (centenas de MB) na 1a vez. Sem isso, so a analise local abaixo executa; automacao de navegador nao finge funcionar.

## Testar de verdade
- Terminal nesta pasta: `node teste-offline.mjs` (sai 0 = passou).
- Navegador: servir a pasta (`python3 -m http.server`) e abrir `index.html`; botao offline nao usa internet. Modulo JS nao abre direito por `file://` em todo navegador.

API externa, se um dia entrar, so agrega por cima — o principal e este offline. Nenhuma chave/segredo neste pacote.
