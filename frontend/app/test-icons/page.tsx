import { TodoIcon, TodoCheckmark } from '@/components/icons/todo-icon';
import Image from 'next/image';

export default function TestIconsPage() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100 dark:from-slate-950 dark:to-slate-900 p-8">
      <div className="max-w-4xl mx-auto space-y-12">
        <div>
          <h1 className="text-4xl font-bold mb-2 bg-gradient-to-r from-indigo-500 via-purple-500 to-pink-500 bg-clip-text text-transparent">
            Icon Test Page
          </h1>
          <p className="text-muted-foreground">
            Testing all generated icons and components
          </p>
        </div>

        {/* React Components */}
        <section className="bg-white dark:bg-slate-800 rounded-2xl p-8 shadow-xl">
          <h2 className="text-2xl font-semibold mb-6">React Icon Components</h2>

          <div className="space-y-6">
            <div>
              <h3 className="text-lg font-medium mb-3">TodoIcon (Full Logo)</h3>
              <div className="flex items-center gap-6 flex-wrap">
                <div className="flex flex-col items-center gap-2">
                  <TodoIcon size={24} />
                  <span className="text-xs text-muted-foreground">24px</span>
                </div>
                <div className="flex flex-col items-center gap-2">
                  <TodoIcon size={32} />
                  <span className="text-xs text-muted-foreground">32px</span>
                </div>
                <div className="flex flex-col items-center gap-2">
                  <TodoIcon size={48} />
                  <span className="text-xs text-muted-foreground">48px</span>
                </div>
                <div className="flex flex-col items-center gap-2">
                  <TodoIcon size={64} />
                  <span className="text-xs text-muted-foreground">64px</span>
                </div>
                <div className="flex flex-col items-center gap-2">
                  <TodoIcon size={128} />
                  <span className="text-xs text-muted-foreground">128px</span>
                </div>
              </div>
            </div>

            <div>
              <h3 className="text-lg font-medium mb-3">TodoCheckmark (Simple)</h3>
              <div className="flex items-center gap-6 flex-wrap">
                <div className="flex flex-col items-center gap-2">
                  <TodoCheckmark size={24} className="text-green-600" />
                  <span className="text-xs text-muted-foreground">24px</span>
                </div>
                <div className="flex flex-col items-center gap-2">
                  <TodoCheckmark size={32} className="text-purple-600" />
                  <span className="text-xs text-muted-foreground">32px</span>
                </div>
                <div className="flex flex-col items-center gap-2">
                  <TodoCheckmark size={48} className="text-indigo-600" />
                  <span className="text-xs text-muted-foreground">48px</span>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* Static Assets */}
        <section className="bg-white dark:bg-slate-800 rounded-2xl p-8 shadow-xl">
          <h2 className="text-2xl font-semibold mb-6">Static Icon Assets</h2>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
            <div>
              <h3 className="text-lg font-medium mb-3">Favicon (32x32)</h3>
              <div className="bg-slate-100 dark:bg-slate-700 rounded-lg p-4 inline-block">
                <Image
                  src="/favicon.ico"
                  alt="Favicon"
                  width={32}
                  height={32}
                  className="pixelated"
                />
              </div>
            </div>

            <div>
              <h3 className="text-lg font-medium mb-3">Apple Touch Icon (180x180)</h3>
              <div className="bg-slate-100 dark:bg-slate-700 rounded-lg p-4 inline-block">
                <Image
                  src="/apple-touch-icon.png"
                  alt="Apple Touch Icon"
                  width={90}
                  height={90}
                />
              </div>
            </div>

            <div>
              <h3 className="text-lg font-medium mb-3">PWA Icon 192x192</h3>
              <div className="bg-slate-100 dark:bg-slate-700 rounded-lg p-4 inline-block">
                <Image
                  src="/icon-192.png"
                  alt="PWA Icon 192"
                  width={96}
                  height={96}
                />
              </div>
            </div>

            <div>
              <h3 className="text-lg font-medium mb-3">PWA Icon 512x512</h3>
              <div className="bg-slate-100 dark:bg-slate-700 rounded-lg p-4 inline-block">
                <Image
                  src="/icon-512.png"
                  alt="PWA Icon 512"
                  width={128}
                  height={128}
                />
              </div>
            </div>

            <div>
              <h3 className="text-lg font-medium mb-3">SVG Source</h3>
              <div className="bg-slate-100 dark:bg-slate-700 rounded-lg p-4 inline-block">
                <Image
                  src="/icon.svg"
                  alt="SVG Icon"
                  width={128}
                  height={128}
                />
              </div>
            </div>
          </div>
        </section>

        {/* Usage Examples */}
        <section className="bg-white dark:bg-slate-800 rounded-2xl p-8 shadow-xl">
          <h2 className="text-2xl font-semibold mb-6">Usage Examples</h2>

          <div className="space-y-6">
            <div>
              <h3 className="text-lg font-medium mb-3">In Navigation</h3>
              <div className="bg-slate-50 dark:bg-slate-900 rounded-lg p-4">
                <div className="flex items-center gap-3">
                  <TodoIcon size={32} />
                  <span className="text-xl font-semibold">Todo App</span>
                </div>
              </div>
            </div>

            <div>
              <h3 className="text-lg font-medium mb-3">Task Completion</h3>
              <div className="bg-slate-50 dark:bg-slate-900 rounded-lg p-4 space-y-2">
                <div className="flex items-center gap-3">
                  <TodoCheckmark size={20} className="text-green-600" />
                  <span className="line-through text-muted-foreground">Complete the project</span>
                </div>
                <div className="flex items-center gap-3">
                  <TodoCheckmark size={20} className="text-green-600" />
                  <span className="line-through text-muted-foreground">Review the code</span>
                </div>
                <div className="flex items-center gap-3">
                  <div className="w-5 h-5 border-2 border-slate-300 rounded" />
                  <span>Deploy to production</span>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* Color Palette Reference */}
        <section className="bg-white dark:bg-slate-800 rounded-2xl p-8 shadow-xl">
          <h2 className="text-2xl font-semibold mb-6">Brand Colors</h2>
          <div className="grid grid-cols-3 gap-4">
            <div>
              <div className="h-24 rounded-lg bg-indigo-400" />
              <p className="mt-2 text-sm font-mono">#818cf8</p>
              <p className="text-xs text-muted-foreground">Indigo</p>
            </div>
            <div>
              <div className="h-24 rounded-lg bg-purple-500" />
              <p className="mt-2 text-sm font-mono">#a855f7</p>
              <p className="text-xs text-muted-foreground">Purple</p>
            </div>
            <div>
              <div className="h-24 rounded-lg bg-pink-500" />
              <p className="mt-2 text-sm font-mono">#ec4899</p>
              <p className="text-xs text-muted-foreground">Pink</p>
            </div>
          </div>
        </section>
      </div>
    </div>
  );
}
