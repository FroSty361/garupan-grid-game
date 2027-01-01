from sqlalchemy import select
from app import create_app
from app.models.matching_game_models import db, Base, Character, CharacterAttribute
from .characters_seed_attribute_data import character_attributes_data
from .characters_seed_data import characters_data

def seed_characters_database():
    app = create_app()

    with app.app_context():
        Base.metadata.create_all(db.engine)

        character_attributes = {}

        for attribute in db.session.scalars(select(CharacterAttribute)).all():
            character_attributes[f"{attribute.category_name}:{attribute.value}"] = attribute

        for category_name, value in character_attributes_data:
            category_name = category_name.strip()
            value = value.strip()

            lookup_key = f"{category_name}:{value}"

            if lookup_key not in character_attributes:
                attribute = CharacterAttribute(category_name=category_name, value=value)
                character_attributes[lookup_key] = attribute

                db.session.add(attribute)

        db.session.commit()

        characters_by_name = {}

        for character in db.session.scalars(select(Character)).all():
            characters_by_name[character.name] = character

        for character_data in characters_data:
            name = character_data["name"].strip()

            icon_url = character_data["icon_path"].strip()
            icon_url_index = icon_url.rfind("/")
            icon_url = icon_url[icon_url_index + 1:]

            resolved_attributes = []

            for attribute_str in character_data["character_attributes"]:
                category_name, values = attribute_str.split(":", 1)
                category_name = category_name.strip()

                for value in values.split("|"):
                    lookup_key = f"{category_name}:{value.strip()}"

                    if lookup_key in character_attributes:
                        resolved_attributes.append(character_attributes[lookup_key])
                    else:
                        print(f"No Attribute Found For Key {lookup_key}")

            if name not in characters_by_name:
                new_character = Character(name=name, icon_url=icon_url, attributes=resolved_attributes)

                db.session.add(new_character)

                characters_by_name[name] = new_character
            else:
                existing_character = characters_by_name[name]

                existing_character.icon_url = icon_url
                existing_character.attributes = resolved_attributes

        db.session.commit()

if __name__ == "__main__":
    seed_characters_database()