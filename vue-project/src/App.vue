<script setup lang="ts">
import {onBeforeMount, ref} from "vue";
import axios from "axios";
import {useRouter} from "vue-router";
import {useUserStore} from "./stores/user_info_store";
import { storeToRefs } from "pinia";
import Cookies from 'js-cookie';

const router = useRouter()
const userInfoStore = useUserStore();
const {
  userInfo
} = storeToRefs(userInfoStore);

onBeforeMount(async () => {
    userInfoStore.checkLogin();
    const r = await axios.get("/api/user/info/")
    userInfo.value = r.data;
    axios.defaults.headers.common['X-CSRFToken'] = Cookies.get("csrftoken");
})

</script>

<template>
    <nav class="navbar navbar-expand navbar-light bg-light mb-3">
        <div class="container">
        <router-link class="navbar-brand" to="/">CarBooking</router-link>
        <div class="navbar-nav">
            <router-link class="nav-link" to="/cars">Машины</router-link>
            <router-link class="nav-link" to="/bookings">Бронирования</router-link>
        </div>
        <div class="navbar-nav" v-if="userInfo && userInfo.is_staff">
            <router-link class="nav-link" to="/categories">Категории</router-link> 
            <router-link class="nav-link" to="/payments">Платежи</router-link>
            <router-link class="nav-link" to="/customers">Клиенты</router-link>
        </div>
        <div class="ms-auto d-flex gap-2">
          <router-link v-if="!(userInfo && userInfo.is_authenticated)" class="btn btn-outline-primary" to="/login">Войти</router-link>
          <button @click="userInfoStore.onLogout" v-else class="btn btn-outline-danger">Выйти</button>
        </div>
        </div>
    </nav>


    <router-view />
</template>

<style scoped lang="scss">

</style>