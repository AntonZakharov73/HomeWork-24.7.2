from api import PetFriends
from settings import valid_email, valid_password
import os

pf = PetFriends()

def test_get_api_key_for_valid_user(email=valid_email, password=valid_password):
    """ Проверяем что запрос API ключа возвращает статус 200 и в тезультате содержится слово key"""

    # Отправляем запрос и сохраняем полученный ответ с кодом статуса в status, а текст ответа в result
    status, result = pf.get_api_key(email, password)

    # Сверяем полученные данные с нашими ожиданиями
    assert status == 200
    assert 'key' in result

def test_get_all_pets_with_valid_key(filter=''):
    """ Проверяем что запрос всех питомцев возвращает не пустой список.
        Для этого сначала получаем API ключ и сохраняем в переменную auth_key. Далее используя этого ключ
        запрашиваем список всех питомцев и проверяем что список не пустой.
        Доступное значение параметра filter - 'my_pets' либо '' """

    _, auth_key = pf.get_api_key(valid_email, valid_password)
    status, result = pf.get_list_of_pets(auth_key, filter)
    assert status == 200
    assert len(result['pets']) > 0

def test_add_new_pet_with_valid_data(name='Барсик', animal_type='кот', age='1', pet_photo='images/cat1.jpg'):
    """Проверяем что можно добавить питомца с корректными данными"""

    # Получаем полный путь изображения питомца и сохраняем в переменную pet_photo
    pet_photo = os.path.join(os.path.dirname(__file__), pet_photo)

    # Запрашиваем ключ API и сохраняем в переменую auth_key
    _, auth_key = pf.get_api_key(valid_email, valid_password)

    # Добавляем питомца
    status, result = pf.add_new_pet(auth_key, name, animal_type, age, pet_photo)

    # Сверяем полученный ответ с ожидаемым результатом
    assert status == 200
    assert result['name'] == name

def test_successful_delete_self_pet():
    """Проверяем возможность удаления питомца"""

    # Получаем ключ auth_key и запрашиваем список своих питомцев
    _, auth_key = pf.get_api_key(valid_email, valid_password)
    _, my_pets = pf.get_list_of_pets(auth_key, "my_pets")

    # Проверяем - если список своих питомцев пустой, то добавляем нового и опять запрашиваем список своих питомцев
    if len(my_pets['pets']) == 0:
        pf.add_new_pet(auth_key, "Жорик", "кот", "2", "images/cat1.jpg")
        _, my_pets = pf.get_list_of_pets(auth_key, "my_pets")

    # Берём id первого питомца из списка и отправляем запрос на удаление
    pet_id = my_pets['pets'][0]['id']
    status, _ = pf.delete_pet(auth_key, pet_id)

    # Ещё раз запрашиваем список своих питомцев
    _, my_pets = pf.get_list_of_pets(auth_key, "my_pets")

    # Проверяем что статус ответа равен 200 и в списке питомцев нет id удалённого питомца
    assert status == 200
    assert pet_id not in my_pets.values()

def test_successful_update_self_pet_info(name='Том', anymal_type='Кот', age=3):
    """Проверяем возможность обновления информации о питомце"""

    # Получаем ключ auth_key и список своих питомцев
    _, auth_key = pf.get_api_key(valid_email, valid_password)
    _, my_pets = pf.get_list_of_pets(auth_key, "my_pets")

    # Если список не пустой, то пробуем обновить его имя, тип и возраст
    if len(my_pets['pets']) > 0:
        status, result = pf.update_pet_info(auth_key, my_pets['pets'][0]['id'], name, anymal_type, age)

        # Проверяем что статус ответа = 200 и имя питомца соответствует заданному
        assert status == 200
        assert result['name'] == name
    else:
        # если спиок питомцев пустой, то выкидываем исключение с текстом об отсутствии своих питомцев
        raise Exception("Тут нет моих питомцев!")

# ДОПОЛНИТЕЛЬНЫЕ ТЕСТЫ

def test_add_new_pet_without_photo(name='Мурка', animal_type='кот', age='3'):
    """Проверяем, что можно добавить питомца без фотографии."""

    _, auth_key = pf.get_api_key(valid_email, valid_password)
    status, result = pf.add_new_pet_without_photo(auth_key, name, animal_type, age)

    assert status == 200
    assert result['name'] == name


def test_add_pet_with_invalid_data(name='', animal_type='кот', age='-1'):
    """Проверяем, что нельзя добавить питомца с некорректными данными."""

    _, auth_key = pf.get_api_key(valid_email, valid_password)
    status, result = pf.add_new_pet(auth_key, name, animal_type, age, 'images/cat1.jpg')

    assert status != 200


def test_get_api_key_for_invalid_user(email='invalid@example.com', password='wrongpassword'):
    """Проверяем, что запрос API ключа для несуществующего пользователя возвращает статус 403."""

    status, result = pf.get_api_key(email, password)

    assert status != 200


def test_get_all_pets_with_invalid_key(filter=''):
    """Проверяем, что запрос всех питомцев с недействительным ключом возвращает статус 403."""

    invalid_auth_key = 'invalid_key'
    status, result = pf.get_list_of_pets(invalid_auth_key, filter)

    assert status != 200


def test_successful_delete_nonexistent_pet():
    """Проверяем попытку удаления несуществующего питомца."""

    _, auth_key = pf.get_api_key(valid_email, valid_password)
    non_existent_pet_id = '999999'
    status, _ = pf.delete_pet(auth_key, non_existent_pet_id)

    assert status != 200


def test_successful_update_nonexistent_pet_info():
    """Проверяем попытку обновления информации о несуществующем питомце."""

    _, auth_key = pf.get_api_key(valid_email, valid_password)
    non_existent_pet_id = '999999'
    status, result = pf.update_pet_info(auth_key, non_existent_pet_id, 'Том', 'Кот', 3)

    assert status != 200


def test_successful_get_pet_info():
    """Проверяем возможность получения информации о питомце."""

    _, auth_key = pf.get_api_key(valid_email, valid_password)
    _, my_pets = pf.get_list_of_pets(auth_key, "my_pets")

    if len(my_pets['pets']) > 0:
        pet_id = my_pets['pets'][0]['id']
        status, result = pf.get_list_of_pets(auth_key, pet_id)

        assert status == 200
        assert result['id'] == pet_id
    else:
        raise Exception("Тут нет моих питомцев!")


def test_add_duplicate_pet():
    """Проверяем возможность добавления питомца с тем же именем и типом."""

    _, auth_key = pf.get_api_key(valid_email, valid_password)
    name = 'Барсик'
    animal_type = 'кот'
    age = '2'

    # Добавляем питомца
    status1, result1 = pf.add_new_pet(auth_key, name, animal_type, age, 'images/cat1.jpg')

    # Пытаемся добавить того же питомца снова
    status2, result2 = pf.add_new_pet(auth_key, name, animal_type, age, 'images/cat1.jpg')

    assert status1 == 200
    assert status2 != 200


def test_update_pet_with_invalid_data():
    """Проверяем возможность обновления питомца с некорректными данными."""

    _, auth_key = pf.get_api_key(valid_email, valid_password)
    _, my_pets = pf.get_list_of_pets(auth_key, "my_pets")

    if len(my_pets['pets']) > 0:
        pet_id = my_pets['pets'][0]['id']
        status, result = pf.update_pet_info(auth_key, pet_id, '', 'Кот', -1)

        assert status != 200
    else:
        raise Exception("Тут нет моих питомцев!")


def test_get_my_pets_when_no_pets():
    """Проверяем, что возвращается пустой список питомцев, если у пользователя нет питомцев."""

    # Предполагаем, что у нас есть действительный email и пароль
    _, auth_key = pf.get_api_key(valid_email, valid_password)

    # Удаляем всех питомцев (если есть) для теста
    _, my_pets = pf.get_list_of_pets(auth_key, "my_pets")
    for pet in my_pets['pets']:
        pf.delete_pet(auth_key, pet['id'])

    # Получаем список питомцев
    status, result = pf.get_list_of_pets(auth_key, "my_pets")

    assert status == 200
    assert result['pets'] == []