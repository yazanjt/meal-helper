
import random
import requests
from flask import Flask, render_template, jsonify, abort

app = Flask(__name__)

BASE_URL = "https://www.themealdb.com/api/json/v1/1"

def get_recipe_for(main_ingredient: str) -> dict:
    # 1. Find meals containing the ingredient
    response = requests.get(
        f"{BASE_URL}/filter.php",
        params={"i": main_ingredient},
        timeout=10
    )

    response.raise_for_status()
    meals = response.json().get("meals")

    if not meals:
        abort(404)

    # 2. Choose a random meal
    meal = random.choice(meals)
    meal_id = meal["idMeal"]

    # 3. Get the full recipe
    response = requests.get(
        f"{BASE_URL}/lookup.php",
        params={"i": meal_id},
        timeout=10
    )

    response.raise_for_status()
    meal = response.json()["meals"][0]

    # 4. Extract ingredients and measures
    ingredients = {}

    for i in range(1, 21):
        ingredient = meal.get(f"strIngredient{i}")
        measure = meal.get(f"strMeasure{i}")

        if ingredient and ingredient.strip():
            ingredients[ingredient.strip()] = (
                measure or ""
            ).strip()

    # 5. Return the required recipe format
    return dict(
        name=meal["strMeal"],
        image=meal["strMealThumb"],
        video=meal["strYoutube"],
        instructions=meal["strInstructions"],
        ingredients=ingredients
    )

@app.route('/')
def index():
    return render_template("index.html")

@app.route('/recipe/<ingredient>')
def recipe(ingredient):
    return render_template(
        "recipe.html",
        ingredient=ingredient,
        recipe=get_recipe_for(ingredient)
    )

@app.route('/recipe/<ingredient>/json')
def recipe_json(ingredient):
    return jsonify(get_recipe_for(ingredient))

if __name__ == '__main__':
    app.run(debug=True)
