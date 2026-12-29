from services.storage import initialize_storage
from services.feedback_manager import FeedbackManager


def show_menu():
    print("\n========== CUSTOMER FEEDBACK SYSTEM ==========")
    print("1. Register Customer")
    print("2. View Customers")
    print("3. Create Survey")
    print("4. View Surveys")
    print("5. Activate Survey")
    print("6. Deactivate Survey")
    print("7. Submit Feedback")
    print("8. View Survey Responses")
    print("9. View Customer Feedback History")
    print("10. Generate Survey Report")
    print("11. Export Survey Responses to CSV")
    print("0. Exit")
    print("==============================================")


def display_customers(manager):
    customers = manager.list_customers()

    if not customers:
        print("No customers registered.")
        return

    print("\nCUSTOMER LIST")

    for customer in customers:
        print(
            f"ID: {customer['id']} | "
            f"Name: {customer['name']} | "
            f"Email: {customer['email']} | "
            f"Phone: {customer['phone']}"
        )


def display_surveys(manager):
    surveys = manager.list_surveys()

    if not surveys:
        print("No surveys available.")
        return

    print("\nSURVEY LIST")

    for survey in surveys:
        status = "Active" if survey["active"] else "Inactive"

        print(
            f"ID: {survey['id']} | "
            f"Title: {survey['title']} | "
            f"Questions: {len(survey['questions'])} | "
            f"Status: {status}"
        )


def display_report(manager, survey_id):
    report = manager.get_survey_report(survey_id)

    print("\n========== SURVEY REPORT ==========")
    print(f"Survey: {report['survey_title']}")
    print(f"Total Responses: {report['total_responses']}")

    for index, question in enumerate(
        report["question_reports"], start=1
    ):
        print(f"\nQuestion {index}: {question['question']}")
        print(f"Total Answers: {question['total_answers']}")

        if question["type"] == "rating":
            print(
                f"Average Rating: "
                f"{question['average_rating']}/5"
            )
            print(
                f"Highest Rating: "
                f"{question['highest_rating']}"
            )
            print(
                f"Lowest Rating: "
                f"{question['lowest_rating']}"
            )

        else:
            for answer in question["text_answers"]:
                print(f"- {answer}")


def main():
    initialize_storage()
    manager = FeedbackManager()

    while True:
        show_menu()

        choice = input("Enter your choice: ").strip()

        try:

            if choice == "1":
                name = input("Customer name: ")
                email = input("Email: ")
                phone = input("Phone: ")

                customer = manager.register_customer(
                    name, email, phone
                )

                print(
                    f"Customer registered successfully. "
                    f"ID: {customer['id']}"
                )

            elif choice == "2":
                display_customers(manager)

            elif choice == "3":
                title = input("Survey title: ")
                description = input("Survey description: ")

                questions = []

                while True:
                    question_text = input(
                        "\nEnter question: "
                    ).strip()

                    print("1. Rating (1 to 5)")
                    print("2. Text Answer")

                    question_choice = input(
                        "Select question type: "
                    ).strip()

                    question_types = {
                        "1": "rating",
                        "2": "text"
                    }

                    if question_choice not in question_types:
                        print("Invalid question type.")
                        continue

                    questions.append({
                        "text": question_text,
                        "type": question_types[question_choice]
                    })

                    more = input(
                        "Add another question? (y/n): "
                    ).strip().lower()

                    if more != "y":
                        break

                survey = manager.create_survey(
                    title, description, questions
                )

                print(
                    f"Survey created successfully. "
                    f"ID: {survey['id']}"
                )

            elif choice == "4":
                display_surveys(manager)

            elif choice in ["5", "6"]:
                display_surveys(manager)

                survey_id = int(input("Enter survey ID: "))

                active = choice == "5"

                manager.set_survey_status(
                    survey_id, active
                )

                print(
                    "Survey activated successfully."
                    if active else
                    "Survey deactivated successfully."
                )

            elif choice == "7":
                display_customers(manager)
                display_surveys(manager)

                customer_id = int(
                    input("Enter customer ID: ")
                )

                survey_id = int(
                    input("Enter survey ID: ")
                )

                survey = manager.get_survey(survey_id)

                if not survey:
                    raise ValueError("Survey not found.")

                answers = []

                print(f"\nSurvey: {survey['title']}")
                print(survey["description"])

                for question in survey["questions"]:
                    print(f"\n{question['text']}")

                    if question["type"] == "rating":
                        answer = input(
                            "Enter rating (1-5): "
                        )
                    else:
                        answer = input("Enter your answer: ")

                    answers.append(answer)

                response = manager.submit_response(
                    customer_id,
                    survey_id,
                    answers
                )

                print(
                    f"Feedback submitted successfully. "
                    f"Response ID: {response['id']}"
                )

            elif choice == "8":
                display_surveys(manager)

                survey_id = int(input("Survey ID: "))

                responses = manager.get_survey_responses(
                    survey_id
                )

                if not responses:
                    print("No responses found.")
                else:
                    survey = manager.get_survey(survey_id)

                    for response in responses:
                        customer = manager.get_customer(
                            response["customer_id"]
                        )

                        print(
                            f"\nResponse ID: {response['id']} | "
                            f"Customer: {customer['name']} | "
                            f"Date: {response['submitted_at']}"
                        )

                        for answer in response["answers"]:
                            question = next(
                                q for q in survey["questions"]
                                if q["id"] == answer["question_id"]
                            )

                            print(
                                f"Q: {question['text']}"
                            )
                            print(f"A: {answer['answer']}")

            elif choice == "9":
                display_customers(manager)

                customer_id = int(
                    input("Customer ID: ")
                )

                responses = manager.get_customer_responses(
                    customer_id
                )

                if not responses:
                    print("No feedback history found.")
                else:
                    for response in responses:
                        survey = manager.get_survey(
                            response["survey_id"]
                        )

                        title = (
                            survey["title"]
                            if survey else "Deleted Survey"
                        )

                        print(
                            f"Response ID: {response['id']} | "
                            f"Survey: {title} | "
                            f"Date: {response['submitted_at']}"
                        )

            elif choice == "10":
                display_surveys(manager)

                survey_id = int(input("Survey ID: "))

                display_report(manager, survey_id)

            elif choice == "11":
                display_surveys(manager)

                survey_id = int(input("Survey ID: "))

                file_path = manager.export_survey_report(
                    survey_id
                )

                print(f"CSV exported successfully: {file_path}")

            elif choice == "0":
                print("Thank you for using Customer Feedback System.")
                break

            else:
                print("Invalid choice. Please try again.")

        except (ValueError, KeyError, TypeError) as error:
            print(f"Error: {error}")

        except OSError as error:
            print(f"File operation error: {error}")


if __name__ == "__main__":
    main()
