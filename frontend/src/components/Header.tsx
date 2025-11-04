import { Leaf, SignOut } from '@phosphor-icons/react'
import { Button } from '@/components/ui/button'

interface HeaderProps {
  onLogout?: () => void
}

export function Header({ onLogout }: HeaderProps) {
  return (
    <header className="border-b border-border bg-card">
      <div className="container mx-auto px-4 py-4 max-w-7xl">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="flex items-center justify-center w-10 h-10 rounded-xl bg-primary text-primary-foreground">
              <Leaf size={24} weight="fill" />
            </div>
            <div>
              <h1 className="text-2xl font-bold tracking-tight">PlantCare</h1>
              <p className="text-sm text-muted-foreground">AI Plant Health Diagnostics</p>
            </div>
          </div>
          {onLogout && (
            <Button variant="ghost" onClick={onLogout} className="gap-2">
              <SignOut size={20} />
              Logout
            </Button>
          )}
        </div>
      </div>
    </header>
  )
}
