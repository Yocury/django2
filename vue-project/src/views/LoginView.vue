<script setup>
import { ref, onBeforeMount } from 'vue';
import axios from 'axios';
import Cookies from 'js-cookie';
import { useRouter } from 'vue-router';
import { useUserStore } from '@/stores/user_info_store';

const username = ref('');
const password = ref('');
const router = useRouter();
const userStore = useUserStore();

async function onSubmit() {
    await axios.post('/api/user/login/', { username: username.value, password: password.value }, { withCredentials: true });
    axios.defaults.headers.common['X-CSRFToken'] = Cookies.get('csrftoken');
    await userStore.checkLogin();
    router.push('/');
}
</script>

<template>
  <div class="container p-4">
    <h3>Вход</h3>
    <form @submit.prevent="onSubmit" class="d-flex flex-column gap-2" style="max-width: 420px">
      <input v-model="username" placeholder="Username" required class="form-control" />
      <input v-model="password" type="password" placeholder="Password" required class="form-control" />
      <button class="btn btn-primary">Войти</button>
    </form>
  </div>
</template>
