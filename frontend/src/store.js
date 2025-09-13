import { defineStore } from 'pinia'
import api from './api'


export const useAuth = defineStore('auth', {
state: () => ({ token: localStorage.getItem('token') || null, is_admin: false }),
actions: {
async login(email, password) {
const { data } = await api.post('/auth/login', { email, password })
this.token = data.access_token
localStorage.setItem('token', data.access_token)
const payload = JSON.parse(atob(data.access_token.split('.')[1]))
this.is_admin = !!payload.is_admin
},
logout() { this.token = null; this.is_admin = false; localStorage.removeItem('token') }
}
})