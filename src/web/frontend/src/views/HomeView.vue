<template>
  <div class="text-center">
    <h1 class="text-4xl font-bold text-gray-900 mb-4">{{ t('home.title') }}</h1>
    <p class="text-xl text-gray-600 mb-8">
      {{ t('home.description') }}
    </p>
    
    <div class="grid grid-cols-1 md:grid-cols-2 gap-6 max-w-4xl mx-auto mt-12">
      <router-link to="/inspirations" class="card hover:shadow-lg transition-shadow">
        <h2 class="text-2xl font-semibold text-primary-600 mb-2">{{ t('home.features.inspiration.title') }}</h2>
        <p class="text-gray-600">
          {{ t('home.features.inspiration.description') }}
        </p>
      </router-link>
      
      <router-link to="/articles" class="card hover:shadow-lg transition-shadow">
        <h2 class="text-2xl font-semibold text-primary-600 mb-2">{{ t('nav.articles') }}</h2>
        <p class="text-gray-600">
          {{ t('home.features.generation.description') }}
        </p>
      </router-link>
    </div>
  </div>
</template>

<script setup>
import { useI18n } from 'vue-i18n'

const { t } = useI18n()
</script>
