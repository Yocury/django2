import { createRouter, createWebHistory } from 'vue-router';
import CarView from '@/views/CarView.vue';
import CategoryView from '@/views/CategoryView.vue';
import BookingView from '@/views/BookingView.vue';
import PaymentView from '@/views/PaymentView.vue';
import CustomersView from '@/views/CustomersView.vue';
import LoginView from '@/views/LoginView.vue';

const routes = [
  { path: '/', redirect: '/cars' },
  { path: '/cars', component: CarView },
  { path: '/categories', component: CategoryView },
  { path: '/bookings', component: BookingView },
  { path: '/payments', component: PaymentView },
  { path: '/customers', component: CustomersView },
  { path: '/login', component: LoginView },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

export default router;
