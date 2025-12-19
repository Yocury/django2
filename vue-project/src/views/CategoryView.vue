  <template>
    <div class="container mt-3">
      <h2>Управление категориями</h2>

      <div class="card mb-3">
        <div class="card-body">
          <h5 class="card-title">Статистика бронирований</h5>
          <div class="row text-center">
            <div class="col">
              <div class="fs-4 fw-bold">{{ stats.total }}</div>
              <div class="text-muted">Всего категорий</div>
            </div>
          </div>
        </div>
      </div>


      <!-- Форма добавления -->
      <div class="card mb-3">
        <div class="card-body">
          <h5 class="card-title">Добавить категорию</h5>
          <div class="row g-2">
            <div class="col">
              <input v-model="newCategory.name" class="form-control" placeholder="Название">
            </div>
            <div class="col">
              <input v-model="newCategory.description" class="form-control" placeholder="Описание">
            </div>
            <div class="col-auto">
              <button @click="addCategory" class="btn btn-primary">Добавить</button>
            </div>
          </div>
        </div>
      </div>

      <!-- Список категорий -->
      <div class="list-group">
        <div v-for="category in categories" :key="category.id" class="list-group-item d-flex justify-content-between align-items-center">
          <div>
            <strong>{{ category.name }}</strong>
            <div class="text-muted small">
              Описание: {{ category.description || '—' }}
            </div>
          </div>
          <div>
            <button @click="openEditModal(category)" class="btn btn-sm btn-warning me-2">Ред</button>
            <button @click="deleteCategory(category.id)" class="btn btn-sm btn-danger">×</button>
          </div>
        </div>
      </div>

      <!-- Модальное окно редактирования -->
      <div class="modal fade" id="editModal" tabindex="-1">
        <div class="modal-dialog">
          <div class="modal-content">
            <div class="modal-header">
              <h5 class="modal-title">Редактировать категорию</h5>
              <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
            </div>
            <div class="modal-body">
              <div class="mb-3">
                <label class="form-label">Название</label>
                <input v-model="editCategory.name" class="form-control">
              </div>
              <div class="mb-3">
                <label class="form-label">Описание</label>
                <input v-model="editCategory.description" class="form-control">
              </div>
            </div>
            <div class="modal-footer">
              <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Отмена</button>
              <button type="button" class="btn btn-primary" data-bs-dismiss="modal" @click="updateCategory">Сохранить</button>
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

  const categories = ref([])
  const newCategory = ref({ name: '', description: '' })
  const editCategory = ref({})

  const stats = ref({
    total: 0,
  })

  async function fetchStats() {
    const response = await axios.get('/api/categories/stats/')
    stats.value = response.data
  }

  async function fetchCategories() {
    const response = await axios.get('/api/categories/')
    categories.value = response.data
    fetchStats()
  }

  async function addCategory() {
    await axios.post('/api/categories/', newCategory.value)
    newCategory.value = { name: '', description: '' }
    fetchCategories()
  }

  function openEditModal(category) {
    editCategory.value = { ...category }
    new bootstrap.Modal(document.getElementById('editModal')).show()
  }

  async function updateCategory() {
    await axios.put(`/api/categories/${editCategory.value.id}/`, editCategory.value)
    fetchCategories()
  }

  async function deleteCategory(id) {
    if (confirm('Удалить категорию?')) {
      await axios.delete(`/api/categories/${id}/`)
      fetchStats()
      fetchCategories()
    }
  }

  onMounted(fetchCategories)
  </script>