import { lazy, Suspense, useEffect, useState, type ComponentType } from 'react';
import { Package, Receipt, Settings as SettingsIcon, ShoppingBag, WifiOff } from 'lucide-react';
import { AppProvider, useApp, useOnline, type Tab } from './state';
import { Toast } from './components/ui';
import { SellScreen } from './screens/SellScreen';
import { SalesScreen } from './screens/SalesScreen';
import { ProductsScreen } from './screens/ProductsScreen';
import { MODE_LABEL, type Mode } from './lib/types';

// Pantallas que no se necesitan al abrir: se cargan aparte para que la app arranque más rápido en teléfonos básicos.
// Una vez precargadas se dibujan directo (sin Suspense), así no hay la espera de ~300 ms que React agrega al revelar contenido.
function preloadable<P extends object>(loader: () => Promise<ComponentType<P>>) {
  let Loaded: ComponentType<P> | null = null;
  let pending: Promise<ComponentType<P>> | null = null;
  const preload = () => (pending ??= loader().then((C) => (Loaded = C)));
  const Lazy = lazy(() => preload().then((C) => ({ default: C })));
  function Screen(props: P) {
    return Loaded ? <Loaded {...props} /> : <Lazy {...props} />;
  }
  return { Screen, preload };
}

const settingsScreen = preloadable(() => import('./screens/SettingsScreen').then((m) => m.SettingsScreen));
const onboardingScreen = preloadable(() => import('./screens/Onboarding').then((m) => m.Onboarding));
const qrScreen = preloadable(() => import('./screens/QrView').then((m) => m.QrView));
const detailScreen = preloadable(() => import('./screens/SaleDetail').then((m) => m.SaleDetail));
const productFormScreen = preloadable(() => import('./screens/ProductForm').then((m) => m.ProductForm));
const SettingsScreen = settingsScreen.Screen;
const Onboarding = onboardingScreen.Screen;
const QrView = qrScreen.Screen;
const SaleDetail = detailScreen.Screen;
const ProductForm = productFormScreen.Screen;

/** Precarga en segundo plano, cuando el teléfono está libre, para que abran al instante. */
function preloadScreens() {
  const run = () => [qrScreen, detailScreen, productFormScreen, settingsScreen].forEach((s) => s.preload().catch(() => {}));
  const w = window as unknown as { requestIdleCallback?: (cb: () => void, o?: { timeout: number }) => void };
  if (w.requestIdleCallback) w.requestIdleCallback(run, { timeout: 2000 });
  else setTimeout(run, 1000);
}

export function App() {
  return (
    <AppProvider>
      <Shell />
    </AppProvider>
  );
}

const TABS: { id: Tab; label: string; icon: typeof ShoppingBag }[] = [
  { id: 'vender', label: 'Vender', icon: ShoppingBag },
  { id: 'ventas', label: 'Ventas', icon: Receipt },
  { id: 'productos', label: 'Productos', icon: Package },
  { id: 'ajustes', label: 'Ajustes', icon: SettingsIcon }
];

function Shell() {
  const app = useApp();
  const { settings, mode, tab, setTab, qrSaleId, detailSaleId, editProduct, sales } = app;
  const online = useOnline();
  const [updateReady, setUpdateReady] = useState(false);
  useEffect(() => {
    const h = () => setUpdateReady(true);
    window.addEventListener('otoo-update', h);
    return () => window.removeEventListener('otoo-update', h);
  }, []);
  const pending = sales.filter((s) => s.status === 'PENDIENTE').length;

  useEffect(() => {
    const root = document.documentElement;
    root.dataset.mode = mode;
    root.style.setProperty('--accent', settings.profiles[mode].accent);
    document.querySelector('meta[name="theme-color"]')?.setAttribute('content', mode === 'adult' ? '#0b0a0e' : settings.profiles[mode].accent);
  }, [mode, settings]);

  useEffect(() => {
    if (settings.onboarded) preloadScreens();
  }, [settings.onboarded]);

  if (!settings.onboarded)
    return (
      <Suspense fallback={<div className="splash">Otoo QR POS</div>}>
        <Onboarding />
      </Suspense>
    );

  return (
    <div className="app">
      <header className="topbar">
        <ModeSwitch />
        {!online && (
          <span className="offline" title="Sin internet">
            <WifiOff size={16} /> Sin internet · todo se guarda
          </span>
        )}
        {updateReady && (
          <button className="update-banner" onClick={() => (window as unknown as { otooUpdate: () => void }).otooUpdate()}>
            Hay una versión nueva · Toca para actualizar
          </button>
        )}
      </header>
      <main className="content">
        {tab === 'vender' && <SellScreen />}
        {tab === 'ventas' && <SalesScreen />}
        {tab === 'productos' && <ProductsScreen />}
        {tab === 'ajustes' && (
          <Suspense fallback={<div className="loading">Cargando…</div>}>
            <SettingsScreen />
          </Suspense>
        )}
      </main>
      <nav className="tabbar">
        {TABS.map((t) => (
          <button key={t.id} className={tab === t.id ? 'active' : ''} onClick={() => setTab(t.id)}>
            <span className="tab-icon">
              <t.icon size={24} />
              {t.id === 'ventas' && pending > 0 && <span className="badge">{pending}</span>}
            </span>
            <span>{t.label}</span>
          </button>
        ))}
      </nav>
      <Suspense fallback={null}>
        {editProduct && <ProductForm />}
        {detailSaleId && <SaleDetail />}
        {qrSaleId && <QrView />}
      </Suspense>
      <Toast />
    </div>
  );
}

function ModeSwitch() {
  const { settings, mode, setMode, cart } = useApp();
  const name = settings.profiles[mode].displayName || 'Otoo QR POS';
  if (settings.enabledModes.length < 2) return <h1 className="brand">{name}</h1>;
  const change = async (m: Mode) => {
    if (m === mode) return;
    if (cart.length && !confirm('Cambiar de modo vacía la venta actual. ¿Continuar?')) return;
    await setMode(m);
  };
  return (
    <div className="mode-switch" role="tablist" aria-label="Modo de venta">
      {(['anime', 'adult'] as Mode[]).map((m) => (
        <button key={m} role="tab" aria-selected={mode === m} className={mode === m ? 'active' : ''} onClick={() => change(m)}>
          {m === 'adult' ? '🖤 ' : '✨ '}
          {MODE_LABEL[m]}
        </button>
      ))}
    </div>
  );
}
