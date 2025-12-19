<template>
  <div class="container mt-3">
    <h2>Управление клиентами</h2>

      <div class="card mb-3">
      <div class="card-body">
        <h5 class="card-title">Статистика пользователей</h5>
        <div class="row text-center">
          <div class="col">
            <div class="fs-4 fw-bold">{{ stats.total }}</div>
            <div class="text-muted">Всего пользователей</div>
          </div>
        </div>
      </div>
    </div>

    <!-- Форма добавления -->
    <div class="card mb-3">
      <div class="card-body">
        <h5 class="card-title">Добавить клиента</h5>
        <div class="row g-2">
          <div class="col">
            <input v-model="newCustomer.full_name" class="form-control" placeholder="ФИО">
          </div>
          <div class="col">
            <input v-model="newCustomer.email" class="form-control" placeholder="Email">
          </div>
          <div class="col">
            <input v-model="newCustomer.phone" class="form-control" placeholder="Телефон">
          </div>
          <div class="col-auto">
            <button @click="addCustomer" class="btn btn-primary">Добавить</button>
          </div>
        </div>
      </div>
    </div>

    <!-- Список клиентов -->
    <div class="list-group">
      <div v-for="customer in customers" :key="customer.id" class="list-group-item d-flex justify-content-between align-items-center">
        <div>
          <strong>{{ customer.full_name }}</strong>
          <div class="text-muted small">
            Email: {{ customer.email }} • Телефон: {{ customer.phone || '—' }} • Создан: {{ formatDate(customer.created_at) }}
          </div>
        </div>
        <div>
          <button @click="openEditModal(customer)" class="btn btn-sm btn-warning me-2">Ред</button>
          <button @click="deleteCustomer(customer.id)" class="btn btn-sm btn-danger">×</button>
        </div>
      </div>
    </div>

    <!-- Модальное окно редактирования -->
    <div class="modal fade" id="editModal" tabindex="-1">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">Редактировать клиента</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <div class="mb-3">
              <label class="form-label">ФИО</label>
              <input v-model="editCustomer.full_name" class="form-control">
            </div>
            <div class="mb-3">
              <label class="form-label">Email</label>
              <input v-model="editCustomer.email" class="form-control">
            </div>
            <div class="mb-3">
              <label class="form-label">Телефон</label>
              <input v-model="editCustomer.phone" class="form-control">
            </div>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Отмена</button>
            <button type="button" class="btn btn-primary" data-bs-dismiss="modal" @click="updateCustomer">Сохранить</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'
import * as bootstrap from 'bootstrap'

const customers = ref([])
const newCustomer = ref({ full_name: '', email: '', phone: '' })
const editCustomer = ref({})

const stats = ref({
  total: 0,

})

async function fetchStats() {
  const response = await axios.get('/api/customers/stats/')
  stats.value = response.data
}


function formatDate(dateString) {
  if (!dateString) return '—'
  return new Date(dateString).toLocaleDateString('ru-RU')
}

async function fetchCustomers() {
  const response = await axios.get('/api/customers/')
  customers.value = response.data
  fetchStats()
}

async function addCustomer() {
  await axios.post('/api/customers/', newCustomer.value)
  newCustomer.value = { full_name: '', email: '', phone: '' }
  fetchCustomers()
}

function openEditModal(customer) {
  editCustomer.value = { ...customer }
  new bootstrap.Modal(document.getElementById('editModal')).show()
}

async function updateCustomer() {
  await axios.put(`/api/customers/${editCustomer.value.id}/`, editCustomer.value)
  fetchCustomers()
}

async function deleteCustomer(id) {
  if (confirm('Удалить клиента?')) {
    await axios.delete(`/api/customers/${id}/`)
    fetchCustomers()
  }
}

onMounted(fetchCustomers)
</script>