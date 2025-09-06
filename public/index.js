var address = "12100 Woodford Dr, Marriottsville, MD 21104"; // Replace with your address

var requestData = {
  address: address
};

var requestConfig = {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json'
  },
  body: JSON.stringify(requestData)
};

fetch('/api', requestConfig)
  .then(function(response) {
    return response.json();
  })
  .then(function(data) {
    // Process the response data
    console.log(data); // The response data as JSON
  })
  .catch(function(error) {
    console.error('Error:', error);
  });
