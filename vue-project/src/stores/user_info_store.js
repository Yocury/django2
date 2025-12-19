import {defineStore} from "pinia";
import {onBeforeMount, ref} from "vue";
import axios from "axios";

export const useUserStore = defineStore("userStore", () => {
    const userInfo = ref({
        is_authenticated: false,
        is_staff: false,
    })
    const userInfo2 = ref({})

    async function checkLogin() {
        let r = await axios.get("/api/user/info/")
        userInfo.value = r.data;
    }

    async function onLogout() {
    let r = await axios.post("/api/user/logout/")
    checkLogin();

    }

    onBeforeMount(async () => {
        checkLogin();

    })

    async function login(username, password) {
        let r = await axios.post("/api/user/login/", {
            username: username,
            password: password,
        })
        checkLogin();
    }

    onBeforeMount(async () => {
    checkLogin();
    const r = await axios.get("/api/user/info/")
    if(r.data.is_authenticated)
    userStore.value = r.data;
    axios.defaults.headers.common['X-CSRFToken'] = Cookies.get("csrftoken");    })

    return {
        userInfo,
        userInfo2,

        onBeforeMount,
        onLogout,
        checkLogin,
        login,
    }
})