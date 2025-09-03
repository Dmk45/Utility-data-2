
from pydantic import BaseModel, Field
from typing import Any




class ProviderInfo(BaseModel):
    provider_name: str = ''
    contact_info: str = ''  # 'email' or 'phone'
    payment_info: str = ''
    request_type: str = ''
    operation_hours: str = ''
    link_to_page: str = ''
    state: str = ''
    mailing_address: str = ''
    deposit_info: str = ''
    payment_options: str = ''  # 'auto' or 'manual'
    additional_scraping_links: list[str] = Field(default_factory=list)
    requirements: list[str] = Field(default_factory=list)
    service_territory: Any = None  # Can be any data type


class Url_Enum(BaseModel):
    url: list[str] = Field(default_factory=list)








# format
 # prov name
 # request type(how the request will be made made) eg email, phone, in person
    # email(email address)
    # phone(phone number)
# hours pf operation
# link to page
# state
# mailing mailing
# requriements(what you need to bring)
# proccesing time
# deposit imformation
# service activation info
# payement options(auto or manaul)
# addiontal scraping lists



# adds
# webserver for nutilti 
# web front end to display results
# get service terriroty
# proformance evaulate (how many are we getting 100% resulst) - for whcih providers
# summary and non technical documentation/presentation (slides) - long term
# zip code retrevial
# to fill in data not found use loop which asks AI which Addiotional link will the requried data be found 

# find which results for which provide are the most helpful# presnetaion

# mcp vs multi propt