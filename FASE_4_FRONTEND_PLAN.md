# 🎨 FASE 4: FRONTEND - DASHBOARD ADMINISTRATIVO

**Objetivo:** Crear interfaz web interactiva para gestionar organizaciones, conjuntos y membresías

**Duración estimada:** 3-5 días de trabajo dedicado

**Inicio:** Después de completar FASE 3

---

## 📋 DESGLOSE DE TAREAS

### Parte 1: Setup Inicial (2-3 horas)

#### 1.1 Crear proyecto React
```bash
# Usar Vite para mejor performance
npm create vite@latest frontend -- --template react-ts

# Navegar a directorio
cd frontend

# Instalar dependencias
npm install
```

#### 1.2 Instalar dependencias principales
```bash
# UI y estilos
npm install -D tailwindcss postcss autoprefixer
npm install -D shadcn-ui

# HTTP client
npm install axios

# State management
npm install @tanstack/react-query zustand

# Validación
npm install zod react-hook-form

# Iconos
npm install lucide-react

# Tablas
npm install @tanstack/react-table

# Toasts y notificaciones
npm install sonner

# Ruteo
npm install react-router-dom

# Desarrollo
npm install -D typescript @types/react @types/node
```

#### 1.3 Configurar Tailwind CSS
```bash
npx tailwindcss init -p
```

**Contenido de `tailwind.config.js`:**
```js
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {},
  },
  plugins: [],
}
```

#### 1.4 Crear estructura de carpetas
```
frontend/
├── src/
│   ├── pages/
│   │   ├── Dashboard.tsx
│   │   ├── Login.tsx
│   │   ├── Organizations.tsx
│   │   ├── Condominiums.tsx
│   │   ├── Memberships.tsx
│   │   ├── Audit.tsx
│   │   └── NotFound.tsx
│   │
│   ├── components/
│   │   ├── common/
│   │   │   ├── Navbar.tsx
│   │   │   ├── Sidebar.tsx
│   │   │   ├── Layout.tsx
│   │   │   └── Loading.tsx
│   │   │
│   │   ├── organizations/
│   │   │   ├── OrganizationList.tsx
│   │   │   ├── OrganizationForm.tsx
│   │   │   ├── OrganizationModal.tsx
│   │   │   └── DeleteConfirm.tsx
│   │   │
│   │   ├── condominiums/
│   │   │   ├── CondominiumList.tsx
│   │   │   ├── CondominiumForm.tsx
│   │   │   └── CondominiumModal.tsx
│   │   │
│   │   ├── memberships/
│   │   │   ├── MembershipList.tsx
│   │   │   ├── MembershipForm.tsx
│   │   │   └── MembershipModal.tsx
│   │   │
│   │   └── audit/
│   │       ├── AuditLog.tsx
│   │       └── AuditFilters.tsx
│   │
│   ├── api/
│   │   ├── client.ts
│   │   ├── organizations.ts
│   │   ├── condominiums.ts
│   │   ├── memberships.ts
│   │   ├── audit.ts
│   │   └── auth.ts
│   │
│   ├── hooks/
│   │   ├── useAuth.ts
│   │   ├── useOrganizations.ts
│   │   ├── useCondominiums.ts
│   │   ├── useMemberships.ts
│   │   └── useAsync.ts
│   │
│   ├── store/
│   │   ├── authStore.ts
│   │   └── uiStore.ts
│   │
│   ├── types/
│   │   ├── index.ts
│   │   ├── api.ts
│   │   └── forms.ts
│   │
│   ├── utils/
│   │   ├── format.ts
│   │   ├── date.ts
│   │   ├── string.ts
│   │   └── validators.ts
│   │
│   ├── App.tsx
│   ├── App.css
│   └── index.css
│
├── Dockerfile
├── docker-compose.yml (opcional)
├── package.json
├── tsconfig.json
└── vite.config.ts
```

---

### Parte 2: Configuración Base (2-3 horas)

#### 2.1 Configurar Vite
**`vite.config.ts`:**
```typescript
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 3000,
    proxy: {
      '/api': 'http://localhost:8080',
      '/auth': 'http://localhost:8000',
    }
  }
})
```

#### 2.2 Configurar TypeScript
**`tsconfig.json`:**
```json
{
  "compilerOptions": {
    "target": "ES2020",
    "useDefineForClassFields": true,
    "lib": ["ES2020", "DOM", "DOM.Iterable"],
    "module": "ESNext",
    "skipLibCheck": true,
    "moduleResolution": "bundler",
    "allowImportingTsExtensions": true,
    "resolveJsonModule": true,
    "allowJs": true,
    "strict": true,
    "esModuleInterop": true,
    "paths": {
      "@/*": ["./src/*"]
    }
  },
  "include": ["src"],
  "references": [{ "path": "./tsconfig.node.json" }]
}
```

#### 2.3 Crear tipos principales
**`src/types/index.ts`:**
```typescript
export interface Organization {
  id: string
  name: string
  organization_type: 'COMPANY' | 'INDEPENDENT'
  address: string
  created_at: string
  created_by: string
}

export interface Condominium {
  id: string
  name: string
  organization_id: string
  address: string
  units_count: number
  created_at: string
}

export interface User {
  id: string
  email: string
  full_name: string
  role: 'SUPER_ADMIN' | 'COMPANY_ADMIN' | 'RESIDENT'
}

export interface Membership {
  id: string
  user_id: string
  organization_id?: string
  condominium_id?: string
  role: string
  created_at: string
}

export interface AuditLog {
  id: string
  action: 'CREATE' | 'UPDATE' | 'DELETE'
  entity_type: string
  entity_id: string
  changes: Record<string, any>
  user_id: string
  created_at: string
}

export interface ApiResponse<T> {
  data: T
  total?: number
  skip?: number
  limit?: number
  cache_hit?: boolean
}

export interface AuthResponse {
  access_token: string
  token_type: string
  user: User
}
```

#### 2.4 Crear cliente HTTP
**`src/api/client.ts`:**
```typescript
import axios, { AxiosInstance } from 'axios'
import { useAuthStore } from '@/store/authStore'

export const apiClient: AxiosInstance = axios.create({
  baseURL: '/api/v1',
  headers: {
    'Content-Type': 'application/json',
  },
})

// Interceptor para agregar token JWT
apiClient.interceptors.request.use(
  (config) => {
    const { token } = useAuthStore()
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error)
)

// Interceptor para manejar errores
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      useAuthStore.getState().logout()
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)
```

#### 2.5 Crear store de autenticación
**`src/store/authStore.ts`:**
```typescript
import { create } from 'zustand'
import { User } from '@/types'

interface AuthStore {
  token: string | null
  user: User | null
  isLoading: boolean
  login: (email: string, password: string) => Promise<void>
  logout: () => void
  setToken: (token: string) => void
  setUser: (user: User) => void
}

export const useAuthStore = create<AuthStore>((set) => ({
  token: localStorage.getItem('token'),
  user: null,
  isLoading: false,

  login: async (email: string, password: string) => {
    set({ isLoading: true })
    try {
      const response = await fetch('/auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password }),
      })
      
      if (!response.ok) throw new Error('Login failed')
      
      const { access_token, user } = await response.json()
      
      localStorage.setItem('token', access_token)
      set({ token: access_token, user })
    } finally {
      set({ isLoading: false })
    }
  },

  logout: () => {
    localStorage.removeItem('token')
    set({ token: null, user: null })
  },

  setToken: (token: string) => {
    localStorage.setItem('token', token)
    set({ token })
  },

  setUser: (user: User) => set({ user }),
}))
```

---

### Parte 3: Componentes Comunes (3-4 horas)

#### 3.1 Layout Principal
**`src/components/common/Layout.tsx`:**
```typescript
import { Navbar } from './Navbar'
import { Sidebar } from './Sidebar'
import { ReactNode } from 'react'

export function Layout({ children }: { children: ReactNode }) {
  return (
    <div className="flex h-screen bg-gray-50">
      <Sidebar />
      <div className="flex-1 flex flex-col">
        <Navbar />
        <main className="flex-1 overflow-auto p-6">
          {children}
        </main>
      </div>
    </div>
  )
}
```

#### 3.2 Navbar
**`src/components/common/Navbar.tsx`:**
```typescript
import { useAuthStore } from '@/store/authStore'
import { LogOut, User } from 'lucide-react'

export function Navbar() {
  const { user, logout } = useAuthStore()

  return (
    <nav className="bg-white border-b border-gray-200 shadow-sm">
      <div className="px-6 py-4 flex justify-between items-center">
        <h1 className="text-2xl font-bold text-gray-900">NEXORA</h1>
        
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-2 text-gray-700">
            <User size={20} />
            <span>{user?.email}</span>
          </div>
          
          <button
            onClick={logout}
            className="flex items-center gap-2 px-4 py-2 text-red-600 hover:bg-red-50 rounded"
          >
            <LogOut size={20} />
            Logout
          </button>
        </div>
      </div>
    </nav>
  )
}
```

#### 3.3 Sidebar
**`src/components/common/Sidebar.tsx`:**
```typescript
import { Link } from 'react-router-dom'
import { 
  Home, 
  Building2, 
  Users, 
  Lock, 
  FileText 
} from 'lucide-react'

export function Sidebar() {
  return (
    <aside className="w-64 bg-gray-900 text-white p-6">
      <div className="mb-8">
        <h2 className="text-xl font-bold">NEXORA</h2>
      </div>
      
      <nav className="space-y-2">
        <NavLink to="/" icon={Home} label="Dashboard" />
        <NavLink to="/organizations" icon={Building2} label="Organizaciones" />
        <NavLink to="/condominiums" icon={Lock} label="Conjuntos" />
        <NavLink to="/memberships" icon={Users} label="Membresías" />
        <NavLink to="/audit" icon={FileText} label="Auditoría" />
      </nav>
    </aside>
  )
}

function NavLink({ to, icon: Icon, label }: any) {
  return (
    <Link
      to={to}
      className="flex items-center gap-3 px-4 py-2 rounded hover:bg-gray-800 transition"
    >
      <Icon size={20} />
      {label}
    </Link>
  )
}
```

---

### Parte 4: Páginas Principales (6-8 horas)

#### 4.1 Dashboard
**`src/pages/Dashboard.tsx`:**
```typescript
import { Layout } from '@/components/common/Layout'
import { useOrganizations } from '@/hooks/useOrganizations'

export function Dashboard() {
  const { organizations } = useOrganizations()

  return (
    <Layout>
      <div className="mb-6">
        <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card
          title="Organizaciones"
          value={organizations?.length ?? 0}
          color="blue"
        />
        <Card
          title="Conjuntos"
          value={0}
          color="green"
        />
        <Card
          title="Miembros"
          value={0}
          color="purple"
        />
        <Card
          title="Logs"
          value={0}
          color="orange"
        />
      </div>
    </Layout>
  )
}

function Card({ title, value, color }: any) {
  return (
    <div className={`bg-${color}-50 border-l-4 border-${color}-500 p-4 rounded`}>
      <p className="text-gray-600">{title}</p>
      <p className="text-3xl font-bold text-gray-900">{value}</p>
    </div>
  )
}
```

#### 4.2 Organizaciones
**`src/pages/Organizations.tsx`:**
```typescript
import { useState } from 'react'
import { Layout } from '@/components/common/Layout'
import { OrganizationList } from '@/components/organizations/OrganizationList'
import { OrganizationModal } from '@/components/organizations/OrganizationModal'
import { Button } from '@/components/common/Button'
import { Plus } from 'lucide-react'

export function Organizations() {
  const [isModalOpen, setIsModalOpen] = useState(false)

  return (
    <Layout>
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-3xl font-bold">Organizaciones</h1>
        <Button
          onClick={() => setIsModalOpen(true)}
          icon={Plus}
        >
          Nueva Organización
        </Button>
      </div>

      <OrganizationList />
      
      {isModalOpen && (
        <OrganizationModal onClose={() => setIsModalOpen(false)} />
      )}
    </Layout>
  )
}
```

#### 4.3 Login
**`src/pages/Login.tsx`:**
```typescript
import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuthStore } from '@/store/authStore'
import { toast } from 'sonner'

export function Login() {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const { login, isLoading } = useAuthStore()
  const navigate = useNavigate()

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    try {
      await login(email, password)
      navigate('/')
    } catch (error) {
      toast.error('Error al iniciar sesión')
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50">
      <div className="w-full max-w-md">
        <h1 className="text-4xl font-bold text-center mb-8">NEXORA</h1>
        
        <form onSubmit={handleSubmit} className="bg-white p-8 rounded shadow">
          <input
            type="email"
            placeholder="Email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            className="w-full px-4 py-2 border rounded mb-4"
          />
          
          <input
            type="password"
            placeholder="Contraseña"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className="w-full px-4 py-2 border rounded mb-6"
          />
          
          <button
            type="submit"
            disabled={isLoading}
            className="w-full bg-blue-600 text-white py-2 rounded hover:bg-blue-700"
          >
            {isLoading ? 'Cargando...' : 'Ingresar'}
          </button>
        </form>
      </div>
    </div>
  )
}
```

---

### Parte 5: Hooks Personalizados (2-3 horas)

#### 5.1 useOrganizations
**`src/hooks/useOrganizations.ts`:**
```typescript
import { useQuery, useMutation } from '@tanstack/react-query'
import { apiClient } from '@/api/client'
import { Organization } from '@/types'
import { toast } from 'sonner'

export function useOrganizations() {
  const { data, isLoading, error, refetch } = useQuery({
    queryKey: ['organizations'],
    queryFn: async () => {
      const { data } = await apiClient.get<{ data: Organization[] }>(
        '/organizations?skip=0&limit=100'
      )
      return data.data
    },
  })

  const createMutation = useMutation({
    mutationFn: async (org: Omit<Organization, 'id' | 'created_at' | 'created_by'>) => {
      const { data } = await apiClient.post<Organization>('/organizations', org)
      return data
    },
    onSuccess: () => {
      toast.success('Organización creada')
      refetch()
    },
    onError: () => {
      toast.error('Error al crear organización')
    },
  })

  return {
    organizations: data,
    isLoading,
    error,
    createOrganization: createMutation.mutate,
    isCreating: createMutation.isPending,
  }
}
```

---

### Parte 6: Tabla de Organizaciones (2-3 horas)

#### 6.1 OrganizationList
**`src/components/organizations/OrganizationList.tsx`:**
```typescript
import { useOrganizations } from '@/hooks/useOrganizations'
import { Table, TableBody, TableHead, TableHeader, TableRow, TableCell } from '@/components/common/Table'
import { Edit, Trash2 } from 'lucide-react'

export function OrganizationList() {
  const { organizations, isLoading } = useOrganizations()

  if (isLoading) return <div>Cargando...</div>

  return (
    <div className="bg-white rounded shadow">
      <Table>
        <TableHeader>
          <TableRow>
            <TableHead>Nombre</TableHead>
            <TableHead>Tipo</TableHead>
            <TableHead>Dirección</TableHead>
            <TableHead>Creado</TableHead>
            <TableHead>Acciones</TableHead>
          </TableRow>
        </TableHeader>
        <TableBody>
          {organizations?.map((org) => (
            <TableRow key={org.id}>
              <TableCell>{org.name}</TableCell>
              <TableCell>{org.organization_type}</TableCell>
              <TableCell>{org.address}</TableCell>
              <TableCell>{new Date(org.created_at).toLocaleDateString()}</TableCell>
              <TableCell>
                <div className="flex gap-2">
                  <button className="p-1 hover:bg-blue-100 rounded">
                    <Edit size={16} />
                  </button>
                  <button className="p-1 hover:bg-red-100 rounded">
                    <Trash2 size={16} />
                  </button>
                </div>
              </TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </div>
  )
}
```

---

### Parte 7: Routing y App Principal (1-2 horas)

#### 7.1 Configurar React Router
**`src/App.tsx`:**
```typescript
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { useAuthStore } from '@/store/authStore'
import { Login } from '@/pages/Login'
import { Dashboard } from '@/pages/Dashboard'
import { Organizations } from '@/pages/Organizations'
import { NotFound } from '@/pages/NotFound'

function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const { token } = useAuthStore()
  
  if (!token) {
    return <Navigate to="/login" replace />
  }
  
  return children
}

export function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<Login />} />
        
        <Route
          path="/"
          element={
            <ProtectedRoute>
              <Dashboard />
            </ProtectedRoute>
          }
        />
        
        <Route
          path="/organizations"
          element={
            <ProtectedRoute>
              <Organizations />
            </ProtectedRoute>
          }
        />
        
        <Route path="*" element={<NotFound />} />
      </Routes>
    </BrowserRouter>
  )
}
```

---

## 🗂️ TAREAS RESUMIDAS

```
✅ Parte 1: Setup Inicial (2-3h)
  ✓ Crear proyecto React + Vite
  ✓ Instalar dependencias
  ✓ Configurar Tailwind
  ✓ Crear estructura de carpetas

✅ Parte 2: Configuración Base (2-3h)
  ✓ Vite config
  ✓ TypeScript config
  ✓ Tipos principales
  ✓ Cliente HTTP + interceptores
  ✓ Store de autenticación

✅ Parte 3: Componentes Comunes (3-4h)
  ✓ Layout principal
  ✓ Navbar
  ✓ Sidebar
  ✓ Buttons, Loading, etc.

✅ Parte 4: Páginas Principales (6-8h)
  ✓ Dashboard
  ✓ Login
  ✓ Organizations
  ✓ Condominiums
  ✓ Memberships
  ✓ Audit

✅ Parte 5: Hooks Personalizados (2-3h)
  ✓ useOrganizations
  ✓ useCondominiums
  ✓ useMemberships
  ✓ useAudit

✅ Parte 6: Tablas y Listas (2-3h)
  ✓ Table component
  ✓ OrganizationList
  ✓ CondominiumList
  ✓ MembershipList

✅ Parte 7: Routing y App (1-2h)
  ✓ React Router setup
  ✓ Protected routes
  ✓ App principal

✅ Parte 8: Testing Frontend (2-3h)
  ✓ Vitest + React Testing Library
  ✓ Tests de componentes
  ✓ Tests de hooks
```

**Total estimado:** 20-30 horas de desarrollo

---

## 🚀 PRÓXIMOS COMANDOS

```bash
# Crear proyecto
npm create vite@latest frontend -- --template react-ts
cd frontend
npm install

# Instalar Tailwind
npm install -D tailwindcss postcss autoprefixer
npx tailwindcss init -p

# Instalar dependencias principales
npm install axios @tanstack/react-query zustand zod react-hook-form lucide-react sonner react-router-dom @tanstack/react-table

# Desarrollo
npm run dev

# Build
npm run build

# Preview
npm run preview
```

---

## 📌 NOTAS IMPORTANTES

1. **API Base:** Recordar que API corre en `http://localhost:8080`
2. **Auth:** Token se guarda en localStorage
3. **Proxy:** Vite redirige /api a backend
4. **State:** Usar Zustand para estado global simple
5. **HTTP:** Usar React Query para cacheo y sincronización
6. **Componentes:** shadcn-ui para UI lista
7. **Estilos:** Tailwind CSS para rapidez
8. **Tipos:** TypeScript strict mode

---

## ✨ CARACTERÍSTICAS POR IMPLEMENTAR

**Mínimo para MVP:**
- ✅ Login con JWT
- ✅ Dashboard (cards de resumen)
- ✅ CRUD Organizaciones
- ✅ CRUD Conjuntos
- ✅ Crear Membresías
- ✅ Tabla de Auditoría (read-only)
- ✅ Protección de rutas

**Fase 2 (Futuro):**
- 🔮 Edición de membresías
- 🔮 Gestión de roles/permisos en UI
- 🔮 Búsqueda y filtros avanzados
- 🔮 Export a CSV/PDF
- 🔮 Gráficas y estadísticas
- 🔮 Dark mode
- 🔮 Responsive mobile

---

**Estado:** 🟡 LISTO PARA INICIAR

Próximo: Crear proyecto y seguir las instrucciones paso-a-paso

---

**Última actualización:** 2025-01-16
