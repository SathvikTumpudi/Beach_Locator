from flask import Flask, render_template, request
import time
import googlemaps  # pip install googlemaps
import pandas as pd  # pip install pandas
import json
import requests
import math


def miles_to_meters(miles):
  try:
    return miles * 1_609.344
  except:
    return 0


API_KEY = 'AIzaSyAItaAkUyCgGxEdfP83eIE73ZRQTi733R4'
map_client = googlemaps.Client(API_KEY)


def getBeaches(address):
  geocode = map_client.geocode(address=address)
  (lat, lng) = map(geocode[0]['geometry']['location'].get, ('lat', 'lng'))

  search_string = 'beaches'
  distance = miles_to_meters(20)
  beach_list = []

  response = map_client.places_nearby(location=(lat, lng),
                                      keyword=search_string,
                                      radius=distance)

  beach_list.extend(response.get('results'))
  next_page_token = response.get('next_page_token')

  while next_page_token:
    time.sleep(2)
    response = map_client.places_nearby(location=(lat, lng),
                                        keyword=search_string,
                                        radius=distance,
                                        page_token=next_page_token)
    beach_list.extend(response.get('results'))
    next_page_token = response.get('next_page_token')

  parsedList = []

  for beach in beach_list:
    try:
      status = "🟢 Open" if (beach["business_status"]
                            == "OPERATIONAL") else "🔴 Closed"
    except Exception as e:
      status = "⚪ Unknown"
    name = beach["name"]
    location = (beach["geometry"]['location']['lat'],
                beach["geometry"]['location']['lng'])
    address = beach["vicinity"]
    try:
      rating = beach["rating"] if beach["user_ratings_total"] > 0 else 3.5
    except Exception as e:
      rating = 3.5
    try:
      image = beach["photos"][0]["photo_reference"]
      image = "https://maps.googleapis.com/maps/api/place/photo?maxwidth=400&photo_reference=" + image + "&key=AIzaSyAItaAkUyCgGxEdfP83eIE73ZRQTi733R4"
      image = requests.get(image).url
    except Exception as e:
      image = "https://lh3.googleusercontent.com/places/AJQcZqJHh7pL-mZbtVwLrD20KLPYrabScJozQVhJrLQAWckFIVj3xRUJKlgXhdgbc8MR_Dx_JBj-cGiYjdyrhfvP0K6XJgtEBPTGrhk=s1600-w400"
    ratingStars = str("🌕" * math.floor(rating)) + str(
      "🌗" * math.ceil(rating - math.floor(rating))) + str(
        "🌑" * math.floor(5 - rating))

    detail = f"""
    {name} [{ratingStars}] {str(rating)}/5 [[linebr]]
    {status} [[linebr]]
    {address} [[linebr]]
    """
    parsedList.append({"details": detail, "image": image})
  return parsedList


app = Flask('app')


@app.route('/')
def hello_world():
  print(request.headers)
  return render_template('index.html', )


@app.route('/api', methods=['POST'])
def api_endpoint():
  # Get the text data from the request
  data = request.json.get('address')
  address = data
  response = {'beaches': getBeaches(address)}
  return response


if __name__ == "__main__":
  app.run(host='0.0.0.0', port=8080)
