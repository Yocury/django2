<template>
  <div class="container mt-3">
    <h2>Управление бронированиями</h2>
    <a href="/api/bookings/excel_unload/" class="btn btn-secondary" download>
      Выгрузить в Excel
    </a>

    <div class="card mb-3">
      <div class="card-body">
        <h5 class="card-title">Статистика бронирований</h5>
        <div class="row text-center">
          <div class="col">
            <div class="fs-4 fw-bold">{{ stats.total }}</div>
            <div class="text-muted">Всего бронирований</div>
          </div>
          <div class="col">
            <div class="fs-4 fw-bold">{{ stats.active }}</div>
            <div class="text-muted">Активные бронирования</div>
          </div>
          <div class="col">
            <div class="fs-4 fw-bold">{{ stats.non_active}}</div>
            <div class="text-muted">Не активные бронирования</div>
          </div>
        </div>
      </div>
    </div>


    <!-- Форма добавления -->
    <div class="card mb-3">
      <div class="card-body">
        <h5 class="card-title">Добавить бронирование</h5>
        <div class="row g-2">
          <div class="col">
            <select v-model="newBooking.customer" class="form-select" placeholder="Клиент">
              <option v-for="customer in customers" :value="customer.id" :key="customer.id">
                {{ customer.full_name || customer.email || customer.id }}
              </option>
            </select>
          </div>
          <div class="col">
            <select v-model="newBooking.car" class="form-select" placeholder="Автомобиль">
              <option v-for="car in cars" :value="car.id" :key="car.id">
                {{ car.brand }} {{ car.model }}
              </option>
            </select>
          </div>
          <div class="col">
            <input type="datetime-local" v-model="newBooking.start_date" class="form-control" placeholder="Начало">
          </div>
          <div class="col">
            <input type="datetime-local" v-model="newBooking.end_date" class="form-control" placeholder="Конец">
          </div>
          <div class="col">
            <select v-model="newBooking.status" class="form-select" placeholder="Статус">
              <option value="active">active</option>
              <option value="completed">completed</option>
              <option value="canceled">canceled</option>
            </select>
          </div>
          <div class="col-auto">
            <button @click="addBooking" class="btn btn-primary">Добавить</button>
          </div>
        </div>
      </div>
    </div>

    <!-- Список бронирований -->
    <div class="list-group">
      <div v-for="booking in bookings" :key="booking.id" class="list-group-item d-flex justify-content-between align-items-center">
        <!-- Контейнер для изображения и текста (слева) -->
        <div class="d-flex align-items-center" style="gap: 10px;">
          <!-- Блок с изображением автомобиля -->
          <div v-show="getCar(booking)?.picture">
            <img :src="getCar(booking).picture" alt="" style="max-height: 100px;">
          </div>
          <!-- Блок с информацией -->
          <div>
            <strong>{{ getCar(booking) ? (getCar(booking).brand + ' ' + getCar(booking).model) : 'Машина' }}</strong>
            <div class="text-muted small">
              Клиент: {{ getCustomerName(booking) }} •
              Начало: {{ formatDate(booking.start_date) }} •
              Конец: {{ formatDate(booking.end_date) }} •
              Статус: {{ booking.status }}
            </div>
          </div>
        </div>
        <!-- Кнопки управления (справа) -->
        <div>
          <button @click="openEditModal(booking)" class="btn btn-sm btn-warning me-2">Ред</button>
          <button @click="deleteBooking(booking.id)" class="btn btn-sm btn-danger">×</button>
        </div>
      </div>
    </div>

    <!-- Модальное окно редактирования (остается без изменений) -->
    <div class="modal fade" id="editModal" tabindex="-1">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">Редактировать бронирование</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <div class="mb-3">
              <label class="form-label">Клиент</label>
              <select v-model="editBooking.customer" class="form-select">
                <option v-for="customer in customers" :value="customer.id" :key="customer.id">
                  {{ customer.full_name || customer.email || customer.id }}
                </option>
              </select>
            </div>
            <div class="mb-3">
              <label class="form-label">Автомобиль</label>
              <select v-model="editBooking.car" class="form-select">
                <option v-for="car in cars" :value="car.id" :key="car.id">
                  {{ car.brand }} {{ car.model }}
                </option>
              </select>
            </div>
            <div class="mb-3">
              <label class="form-label">Начало</label>
              <input type="datetime-local" v-model="editBooking.start_date" class="form-control">
            </div>
            <div class="mb-3">
              <label class="form-label">Конец</label>
              <input type="datetime-local" v-model="editBooking.end_date" class="form-control">
            </div>
            <div class="mb-3">
              <label class="form-label">Статус</label>
              <select v-model="editBooking.status" class="form-select">
                <option value="active">active</option>
                <option value="completed">completed</option>
                <option value="canceled">canceled</option>
              </select>
            </div>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Отмена</button>
            <button type="button" class="btn btn-primary" data-bs-dismiss="modal" @click="updateBooking">Сохранить</button>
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

const bookings = ref([])
const customers = ref([])
const cars = ref([])
const stats = ref({
  total: 0,
  active: 0,
  non_active: 0
})

const newBooking = ref({
  customer: null,
  car: null,
  start_date: '',
  end_date: '',
  status: 'active'
})

const editBooking = ref({})

function formatDate(iso) {
  if (!iso) return '—'
  return new Date(iso).toLocaleString('ru-RU')
}

async function fetchStats() {
  const response = await axios.get('/api/bookings/stats/')
  stats.value = response.data
}

function getCar(booking) {
  if (!booking) return null
  if (booking.car && typeof booking.car === 'object') return booking.car
  return cars.value.find(c => c.id === booking.car) || null
}

function getCustomerName(booking) {
  if (!booking) return ''
  if (booking.customer && typeof booking.customer === 'object') {
    return booking.customer.full_name || booking.customer.email || booking.customer.id
  }
  const customer = customers.value.find(c => c.id === booking.customer)
  return customer ? (customer.full_name || customer.email || customer.id) : booking.customer || ''
}

async function loadData() {
  const [bookingsRes, carsRes, customersRes] = await Promise.all([
    axios.get('/api/bookings/'),
    axios.get('/api/cars/'),
    axios.get('/api/customers/')
  ])
  bookings.value = bookingsRes.data
  cars.value = carsRes.data
  customers.value = customersRes.data
  
  await fetchStats()
}

async function addBooking() {
  const payload = {
    customer: newBooking.value.customer,
    car: newBooking.value.car,
    start_date: new Date(newBooking.value.start_date).toISOString(),
    end_date: new Date(newBooking.value.end_date).toISOString(),
    status: newBooking.value.status
  }
  
  await axios.post('/api/bookings/', payload)
  newBooking.value = {
    customer: customers.value[0]?.id || null,
    car: cars.value[0]?.id || null,
    start_date: '',
    end_date: '',
    status: 'active'
  }
  await loadData()
  await fetchStats()
}

function openEditModal(booking) {
  editBooking.value = { ...booking }
  new bootstrap.Modal(document.getElementById('editModal')).show()
}


async function updateBooking() {
  const payload = {
    customer: editBooking.value.customer,
    car: editBooking.value.car,
    start_date: new Date(editBooking.value.start_date).toISOString(),
    end_date: new Date(editBooking.value.end_date).toISOString(),
    status: editBooking.value.status
  }
  
  await axios.put(`/api/bookings/${editBooking.value.id}/`, payload)
  await loadData()
  await fetchStats()
}

async function deleteBooking(id) {
  if (confirm('Удалить бронирование?')) {
    await axios.delete(`/api/bookings/${id}/`)
    await loadData()
  }
}

onMounted(loadData)
</script>