function refreshData() {
  document.querySelector('#loadingIcon').style.display = 'inline-block'
  event_data = {
    new_model_name: 'textcat_mocker_sad',
    example: window.prodigy.content,
  }
  window.prodigy
    .event('refresh_model', event_data)
    .then(updated_example => {
      console.log('Updating Current Example with new data:', updated_example)
      window.prodigy.update(updated_example)
      document.querySelector('#loadingIcon').style.display = 'none'
    })
    .catch(err => {
      console.error('Error in Event Handler:', err)
    })
}
console.log('here')
/* this does not fire below */
document.addEventListener('prodigyscriptloaded', loadEvent => {
  console.log('prodigyscriptloaded')
  if (loadEvent.detail.url.endsWith('sentiment-refresh.js')) {
    // only run this code 1 time when the current script
    // ("sentiment-refresh.js") has finished loading
    document.addEventListener('prodigyanswer', answerEvent => {
      const { answer, task } = answerEvent.detail
      console.log('The answer was: ', answer)
    })

    document.addEventListener('prodigysave', event => {
      /*const { answer, task } = event.detail*/
      console.log('Saved: '/*, answer*/)
    })
  }
})
document.addEventListener('prodigyanswer', answerEvent => {
  const { answer, task } = answerEvent.detail
  console.log('HERE answer was: ', answer)
})
document.addEventListener('prodigysave', event => {
  /*const { answer, task } = event.detail*/
  console.log('HERE Saved: '/*, answer*/)
})

function saveData() {
  console.log('saveData')
  window.prodigy
    .save()
/*    // Cannot read properties of undefined (reading 'then')
    .then(() => {
      console.log('Saved')
    })*/
}

