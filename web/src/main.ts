import { createApp } from 'vue'
import App from './App.vue'
import './styles.css'
import { watchDrags } from './state/drag'
import { connect } from './state/host'
import { watchKeys } from './state/keys'
import { watchLasso } from './state/lasso'
import { closed } from './state/map'
import { receive } from './state/messages'

createApp(App).mount('#app')
watchDrags()
watchLasso()
watchKeys()
connect(receive, closed)
