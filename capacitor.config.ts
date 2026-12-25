import type { CapacitorConfig } from '@capacitor/cli';

const config: CapacitorConfig = {
  appId: 'com.otoosan.otooqrpos',
  appName: 'Otoo QR POS',
  webDir: 'dist',
  android: {
    // Los enlaces externos (ticket público, WhatsApp, redes) se abren en el navegador/app correspondiente
    allowMixedContent: false,
    // La app se compila para Chrome 64+; con un WebView más viejo se muestra una página con instrucciones
    minWebViewVersion: 64
  },
  server: {
    errorPath: 'webview-viejo.html'
  },
  plugins: {
    SystemBars: {
      insetsHandling: 'native',
      initialViewportFitValueHint: 'cover'
    }
  }
};

export default config;
