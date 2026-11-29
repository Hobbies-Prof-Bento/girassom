// Gera os PDFs dos dois manuais a partir do HTML. Uso: node gerar_pdf.js   (precisa do Playwright com Chromium)
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const b = await chromium.launch();
  for (const n of ['manual_A_placa', 'manual_B_fios']) {
    const p = await b.newPage(); await p.goto('file://' + path.join(__dirname, 'html', n + '.html')); await p.waitForTimeout(1500);
    await p.evaluate(() => document.querySelectorAll('img[loading=lazy]').forEach(i => i.loading = 'eager')); await p.waitForTimeout(800);
    await p.pdf({ path: path.join(__dirname, n + '.pdf'), format: 'A4', printBackground: true, preferCSSPageSize: true,
      displayHeaderFooter: true, headerTemplate: '<span></span>',
      footerTemplate: '<div style="font-size:8px;width:100%;text-align:center;color:#666;font-family:Arial">Girassom · ' + (n.includes('_A_') ? 'manual A (placa de circuito)' : 'manual B (fios soldados)') + ' · <span class="pageNumber"></span> / <span class="totalPages"></span></div>',
      margin: { top: '11mm', bottom: '13mm', left: '12mm', right: '12mm' } });
    await p.close(); console.log('ok', n + '.pdf');
  }
  await b.close();
})();
