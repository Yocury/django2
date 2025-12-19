<template>
  <div class="container mt-3">
    <h2>Управление платежами</h2>

        <div class="card mb-3">
      <div class="card-body">
        <h5 class="card-title">Статистика плажей</h5>
        <div class="row text-center">
          <div class="col">
            <div class="fs-4 fw-bold">{{ stats.total }}</div>
            <div class="text-muted">Всего платежей</div>
          </div>
          <div class="col">
            <div class="fs-4 fw-bold">{{ stats.total_amount }}</div>
            <div class="text-muted">Всего средств</div>
          </div>
          <div class="col">
            <div class="fs-4 fw-bold">{{ stats.total_card }}</div>
            <div class="text-muted">Всего оплат по карте</div>
          </div>
          <div class="col">
            <div class="fs-4 fw-bold">{{ stats.total_cash }}</div>
            <div class="text-muted">Всего оплат наличными</div>
          </div>
        </div>
      </div>
    </div>


    <!-- Форма добавления -->
    <div class="card mb-3">
      <div class="card-body">
        <h5 class="card-title">Добавить платёж</h5>
        <div class="row g-2">
          <div class="col">
            <select v-model="newPayment.booking" class="form-select" placeholder="Бронирование">
              <option v-for="booking in bookings" :value="booking.id" :key="booking.id">
                #{{ booking.id }} — автомобиль: {{ getCarName(booking) }}
              </option>
            </select>
          </div>
          <div class="col">
            <input type="number" step="0.01" v-model.number="newPayment.amount" class="form-control" placeholder="Сумма">
          </div>
          <div class="col">
            <select v-model="newPayment.payment_method" class="form-select">
              <option value="card">Карта</option>
              <option value="cash">Наличные</option>
            </select>
          </div>
          <div class="col-auto">
            <button @click="addPayment" class="btn btn-primary">Добавить</button>
          </div>
        </div>
      </div>
    </div>

    <!-- Список платежей -->
    <div class="list-group">
      <div v-for="payment in payments" :key="payment.id" class="list-group-item d-flex justify-content-between align-items-center">
        <div>
          <strong>Платёж #{{ payment.id }}</strong>
          <div class="text-muted small">
            Бронирование: #{{ payment.booking }} • Сумма: {{ payment.amount }} руб. • 
            Метод: {{ getMethodLabel(payment.payment_method) }}
          </div>
        </div>
        <div>
          <button @click="openEditModal(payment)" class="btn btn-sm btn-warning me-2">Ред</button>
          <button @click="deletePayment(payment.id)" class="btn btn-sm btn-danger">×</button>
        </div>
      </div>
    </div>

    <!-- Модальное окно редактирования -->
    <div class="modal fade" id="editModal" tabindex="-1">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">Редактировать платёж</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <div class="mb-3">
              <label class="form-label">Бронирование</label>
              <select v-model="editPayment.booking" class="form-select">
                <option v-for="booking in bookings" :value="booking.id" :key="booking.id">
                  #{{ booking.id }} — {{ getCarName(booking) }}
                </option>
              </select>
            </div>
            <div class="mb-3">
              <label class="form-label">Сумма</label>
              <input type="number" step="0.01" v-model.number="editPayment.amount" class="form-control">
            </div>
            <div class="mb-3">
              <label class="form-label">Метод оплаты</label>
              <select v-model="editPayment.payment_method" class="form-select">
                <option value="card">Карта</option>
                <option value="cash">Наличные</option>
              </select>
            </div>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Отмена</button>
            <button type="button" class="btn btn-primary" data-bs-dismiss="modal" @click="updatePayment">Сохранить</button>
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

const payments = ref([])
const bookings = ref([])

const newPayment = ref({
  booking: null,
  amount: 0,
  payment_method: 'card'
})

const editPayment = ref({})

function getMethodLabel(method) {
  const labels = {
    card: 'Карта',
    cash: 'Наличные'
  }
  return labels[method] || method
}

function getCarName(booking) {
  return booking?.car?.brand && booking?.car?.model 
    ? `${booking.car.brand} ${booking.car.model}`
    : `Автомобиль #${booking.car || '?'}`
}

const stats = ref({
  total: 0,
  total_amount: 0,
  total_card: 0,
  total_cash: 0
})

async function fetchStats() {
  const response = await axios.get('/api/payments/stats/')
  stats.value = response.data
}

async function fetchAll() {
  const [paymentsRes, bookingsRes] = await Promise.all([
    axios.get('/api/payments/'),
    axios.get('/api/bookings/'),
    fetchStats()
  ])
  
  payments.value = paymentsRes.data
  bookings.value = bookingsRes.data
  
  if (bookings.value.length && newPayment.value.booking === null) {
    newPayment.value.booking = bookings.value[0].id
  }
}

async function addPayment() {
  await axios.post('/api/payments/', newPayment.value)
  newPayment.value = {
    booking: bookings.value[0]?.id || null,
    amount: 0,
    payment_method: 'card'
  }
  fetchAll()
}

function openEditModal(payment) {
  editPayment.value = { ...payment }
  new bootstrap.Modal(document.getElementById('editModal')).show()
}

async function updatePayment() {
  await axios.put(`/api/payments/${editPayment.value.id}/`, editPayment.value)
  fetchAll()
}

async function deletePayment(id) {
  if (confirm('Удалить платёж?')) {
    await axios.delete(`/api/payments/${id}/`)
    fetchAll()
  }
}

onMounted(fetchAll)
</script>