<template>
  <div class="container mt-3">
    <h2>Управление автомобилями</h2>
    <a href="/api/cars/excel_unload/" class="btn btn-secondary" download>
      Выгрузить в Excel
    </a>
    

    <!-- Статистика -->
    <div class="card mb-3">
      <div class="card-body">
        <h5 class="card-title">Статистика автомобилей</h5>
        <div class="row text-center">
          <div class="col">
            <div class="fs-4 fw-bold">{{ stats.count }}</div>
            <div class="text-muted">Всего машин</div>
          </div>
        </div>
      </div>
    </div>

    <!-- Форма добавления -->
    <div class="card mb-3">
      <div class="card-body">
        <h5 class="card-title">Добавить автомобиль</h5>
        <div class="row g-2">
          <div class="col">
            <input v-model="newCar.brand" class="form-control" placeholder="Марка">
          </div>
          <div class="col">
            <input v-model="newCar.model" class="form-control" placeholder="Модель">
          </div>
          <div class="col">
            <input v-model="newCar.year" class="form-control" placeholder="Год">
          </div>
          <div class="col-auto">
            <input v-model="newCar.number_plate" class="form-control" placeholder="Номер">
          </div>
          <div class="col- ">
            <input class="form-control" type="file" ref ="carsPicturesRef" @change="CarsAddPictureChange">
          </div>
          <div class="col">
            <img :src="carsAddImageUrl" alt="" style="max-height: 100px;">
          </div>
          <div class="col-auto">
            <button @click="addCar" class="btn btn-primary">Добавить</button>
          </div>
        </div>
      </div>
    </div>

    <div class="row g-2">
      <div class="col-auto">
        <button @click="filterByYear" class="btn btn-secondary"> Фильтр по году </button>
      </div>
      <div class="col-auto">
        <button @click="filterByBrand" class="btn btn-secondary"> Фильтр по бренду </button>
      </div>
    </div>


    <!-- Список автомобилей -->
    <div class="list-group">
      <div v-for="car in cars" :key="car.id" class="list-group-item d-flex justify-content-between align-items-center">
        <div class="d-flex align-items-center" style="gap: 10px;">
          <div v-show="car.picture">
            <img :src="car.picture" alt="" style="max-height: 100px; cursor:pointer;" @click="openImageModal(car.picture)">
          </div>
          <div>
            <strong>{{ car.brand }} {{ car.model }}</strong>
            <div class="text-muted small">
              Год: {{ car.year || '—' }} Номер: {{ car.number_plate }} Категория: {{ car.category_name || '—' }}

            </div>
          </div>
        </div>
        <div>
          <button @click="openEditModal(car)" class="btn btn-sm btn-warning me-2">Ред</button>
          <button @click="deleteCar(car.id)" class="btn btn-sm btn-danger">×</button>
        </div>
      </div>
    </div>

    <!-- Модальное окно для просмотра изображения  -->
    <div class="modal fade" id="carImageModal" tabindex="-1">
      <div class="modal-dialog modal-dialog-centered">
        <div class="modal-content">
          <div class="modal-body p-0 position-relative">
            <img v-if="imageModalSrc" :src="imageModalSrc" class="img-fluid w-100" style="object-fit:contain; max-height:80vh;" alt="preview">
          </div>
        </div>
      </div>
    </div>

    <!-- Модальное окно редактирования -->
    <div class="modal fade" id="editModal" tabindex="-1">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">Редактировать автомобиль</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <div class="mb-3">
              <label class="form-label">Марка</label>
              <input v-model="editCar.brand" class="form-control">
            </div>
            <div class="mb-3">
              <label class="form-label">Модель</label>
              <input v-model="editCar.model" class="form-control">
            </div>
            <div class="mb-3">
              <label class="form-label">Год</label>
              <input v-model="editCar.year" class="form-control">
            </div>
            <div class="mb-3">
              <label class="form-label">Номер</label>
              <input v-model="editCar.number_plate" class="form-control">
            </div>
                     <div class="col">
            <input class="form-control" type="file" ref ="carsPicturesRef" @change="CarsAddPictureChange">
            </div>
            <div class="col">
              <img :src="carsAddImageUrl" alt="" style="max-height: 100px;">
            </div>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Отмена</button>
            <button type="button" class="btn btn-primary" data-bs-dismiss="modal" @click="updateCar">Сохранить</button>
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

const cars = ref([])
const categories = ref([])
const stats = ref({
  count: 0,
  avg: 0,
  max: 0,
  min: 0
})
const carsPicturesRef = ref()
const carsAddImageUrl = ref()
const newCar = ref({ brand: '', model: '', year: '', number_plate: '' })
const editCar = ref({})

async function exportToExcel() {
  const response = await axios.get('/api/cars/excel_unload/', {
    responseType: 'blob'
  })
  response
}

async function filterByYear() {
  const year = prompt('Введите год для фильтрации:')
  if (year) {
    const response = await axios.get(`/api/cars/?year=${year}`)
    cars.value = cars.value.filter(car => car.year == year)
  }
}

async function filterByBrand() {
  const brand = prompt('Введите бренд для фильтрации:')
  if (brand) {
    const response = await axios.get(`/api/cars/?brand=${brand}`)
    cars.value = cars.value.filter(car => car.brand == brand)
  }
}



const imageModalSrc = ref(null)

async function fetchCars() {
  const response = await axios.get('/api/cars/')
  cars.value = response.data
}

async function fetchCategories(params) {
  const response = await axios.get('/api/categories/')
  categories.value = response.data
}

async function fetchStats() {
  const response = await axios.get('/api/cars/stats/')
  stats.value = response.data
}

async function CarsAddPictureChange() {
    carsAddImageUrl.value = URL.createObjectURL(carsPicturesRef.value.files[0])
}

async function addCar() {
  const formData = new FormData()
  formData.append('picture', carsPicturesRef.value.files[0])
  formData.append('brand', newCar.value.brand)
  formData.append('model', newCar.value.model) 
  formData.append('year', newCar.value.year)
  formData.append('number_plate', newCar.value.number_plate)

  await axios.post('/api/cars/', formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
  await fetchCars()
  await fetchStats()
}

function openImageModal(src) {
  imageModalSrc.value = src
  const modal = new bootstrap.Modal(document.getElementById('carImageModal'))
  modal.show()
}

function closeImageModal() {
  const modalEl = document.getElementById('carImageModal')
  const inst = bootstrap.Modal.getInstance(modalEl)
  inst.hide()
  imageModalSrc.value = null
}

function openEditModal(car) {
  editCar.value = { ...car }
  new bootstrap.Modal(document.getElementById('editModal')).show()
}

async function updateCar() {
  await axios.put(`/api/cars/${editCar.value.id}/`, editCar.value)
  await fetchCars()
  await fetchStats()
}

async function deleteCar(id) {
  if (confirm('Удалить автомобиль?')) {
    await axios.delete(`/api/cars/${id}/`)
    await fetchCars()
    await fetchStats()
  }
}

onMounted(async () => {
  fetchCars()
  fetchCategories()
  fetchStats()
})
</script>