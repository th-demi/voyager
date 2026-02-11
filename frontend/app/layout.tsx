import type { Metadata, Viewport } from 'next'
import { Inter } from 'next/font/google'

import { Providers } from '@/components/providers'
import { Toaster } from '@/components/ui/sonner'

import '@/styles/globals.css'

const inter = Inter({ 
  subsets: ['latin'],
  variable: '--font-sans',
})

export const metadata: Metadata = {
  title: {
    default: 'Voyager - AI Trip Planner',
    template: '%s | Voyager',
  },
  description: 'Hyper-personalized trip planning with real-time adaptation',
  keywords: ['travel', 'trip planner', 'AI', 'itinerary', 'optimization'],
  authors: [{ name: 'Voyager Team' }],
  openGraph: {
    type: 'website',
    locale: 'en_US',
    url: 'https://voyager.app',
    siteName: 'Voyager',
  },
}

export const viewport: Viewport = {
  themeColor: [
    { media: '(prefers-color-scheme: light)', color: 'white' },
    { media: '(prefers-color-scheme: dark)', color: 'black' },
  ],
  width: 'device-width',
  initialScale: 1,
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body className={`${inter.variable} font-sans antialiased`}>
        <Providers>
          {children}
          <Toaster position="top-right" richColors />
        </Providers>
      </body>
    </html>
  )
}