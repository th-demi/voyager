import { ReactNode } from 'react'

export default function AuthLayout({ children }: { children: ReactNode }) {
  return (
    <div className="flex min-h-screen flex-col items-center justify-center bg-gradient-to-b from-background to-muted p-4">
      <div className="w-full max-w-md space-y-8">
        <div className="text-center">
          <h1 className="text-3xl font-bold tracking-tight text-primary">Voyager</h1>
          <p className="mt-2 text-sm text-muted-foreground">
            Your AI-powered travel companion
          </p>
        </div>
        {children}
      </div>
    </div>
  )
}