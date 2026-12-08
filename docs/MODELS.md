# HempDB Models

This page outlines the models defining our database schema and is intended for developers

## EER Diagram

This diagram shows the application models, their key fields, and the Django user referenced by `pending_change`. Update it alongside changes to the models or their relationships.

```mermaid
erDiagram
    direction LR

    industry |o..o{ company : classifies
    status |o..o{ company : describes
    grower |o..o{ company : classifies
    industry |o..o{ pending_company : classifies
    status |o..o{ pending_company : describes
    grower |o..o{ pending_company : classifies

    company }o..o{ solution : has
    company }o..o{ category : has
    company }o..o{ stakeholder_group : has
    company }o..o{ stage : has
    company }o..o{ product_group : has

    pending_company }o..o{ solution : has
    pending_company }o..o{ category : has
    pending_company }o..o{ stakeholder_group : has
    pending_company }o..o{ stage : has
    pending_company }o..o{ product_group : has

    company |o..o{ pending_change : "is target of"
    pending_company |o..o{ pending_change : "supplies proposed data for"
    auth_user |o..o{ pending_change : authors
    pending_company |o..o{ upload_index : "is referenced by text ID"
    category |o..o{ stakeholder_group : "is referenced by integer ID"

    company {
        bigint id PK
        string Name
        string Country
        string parentCompany "Free text"
        bigint Industry_id FK
        bigint Status_id FK
        bigint Grower_id FK
    }
    pending_company {
        bigint id PK
        string Name
        string Country
        string parentCompany "Free text"
        bigint Industry_id FK
        bigint Status_id FK
        bigint Grower_id FK
        uuid import_batch_id "Temporary import token"
    }
    pending_change {
        bigint id PK
        bigint company_id FK
        bigint pending_company_id FK
        int author_id FK
        string changeType
        string status
        datetime created_at
        uuid upload_batch "Batch review token"
    }
    upload_index {
        bigint id PK
        string pendingID "Application-managed reference"
    }
    stakeholder_group {
        bigint id PK
        string stakeholderGroup
        int category "Application-managed reference"
    }
    resource {
        bigint id PK
        string type
        string title
        smallint priority
    }
```

The two edges labeled **referenced by ID** represent application-managed references without database foreign-key constraints. `CompanyDetail` is abstract and supplies the fields shared by `company` and `pending_company`.

## `company` Model

This is the main model representing the bulk of the data we store. Since the CMCI mainly collects data on companies, it only made sense to have company be the main model. 

| Column          | Description                           |
|-----------------|---------------------------------------|
| id              | Unique primary key int                |
| SrcKey          | Institution that created this entry   |
| Name            | Name of the company                   |
| Headquarters    | Location of headquarters              |
| Address         | Company's street address              |
| Sales           | Annual revenue                        |
| Product         |                                       |
| City            |                                       |
| State           | USPS code for USA companies, else free text |
| ZIP             | Optional; 5 digits or ZIP+4 for USA companies |
| Country         |                                       |
| Website         |                                       |
| Products        |                                       |
| ProductsPageUrl | Optional https:// products page link  |
| sasContact      |                                       |
| Description     | Description of company                |
| pubPriv         | Public or private company             |
| Ticker          | Stock ticker                          |
| Naics           |                                       |
| Phone           |                                       |
| Email           |                                       |
| Stakeholder     |                                       |
| Principal       |                                       |
| Founded         |                                       |
| Employees       | Number of employees                   |
| parentCompany   |                                       |
| onMarket        |                                       |
| productName     |                                       |
| SKU             |                                       |
| Notes           |                                       |
| processingFocus |                                       |
| facilitySize    |                                       |
| biomassCap      |                                       |
| extractionType  |                                       |
| GMP             |                                       |
| news            |                                       |
| reviews         |                                       |
| Grower_id       | Foreign key to grower                 |
| Industry_id     | Foreign key to industry               |
| Status_id       | Foreign key to status                 |
| Latitude        |                                       |
| Longitude       |                                       |
| dateCreated     |                                       |
| lastUpdated     |                                       |

## `pending_company` Model

This is a duplicate of the company table, but meant to hold companies that are awaiting approval by an admin. This table is intended to work in tandem with the pending_change table.

## `pending_change` Model

This table holds information on all pending changes. This table serves as the data source for the "changes approval" feature that admins have access to. It displays all currently pending changes that need to be reviewed (approved or denied). Changes can be deletes (a company deletion), edits (a company edit), or a creation (company creation). 

| Column     	     | Description                                                      |
|--------------------|------------------------------------------------------------------|
| id                 | Unique primary key int                                           |
| changeType 	     | Type of change: `edit`, `create`, `delete`                       |
| author_id  	     | Foreign key ID of the user who made the change 	                |
| company_id  	     | Foreign key ID of the company (NULL if type == `create`)         |
| created_at  	     | Date and time the change was created                             |
| pending_company_id | Foreign key ID of the pending_company (NULL if type == `delete`) |

## Many-to-many Models

Companies have five many-to-many fields:
1. Stakeholder Group
2. Product Group
3. Category
4. Stage
5. Solution

Each attribute has a reference table and separate Django-generated join tables for `company` and `pending_company`. The [EER diagram](#eer-diagram) represents those join tables with many-to-many edges.

## `resource` Model

This table holds all the resources that can be managed in the admin tools. For instructions on configuring resources, such as home page articles and page text, visit the [admin documentation](ADMIN.md#resources).

| Column   | Description                                                                               |
|----------|-------------------------------------------------------------------------------------------|
| id       | Unique primary key int                                                                    |
| type     | Type of resource (see [documentation](ADMIN.md#resource-fields))                          |
| title    | Used for articles and the homepage title                                                  |
| url      | Used for articles only (link to article)                                                  |
| image    | Image URL (**not supported currently**)                                                   |
| text     | Varies by resource type (see [documentation](ADMIN.md#resource-fields))                   |
| priority | Enables sorting of articles homepage (see [documentation](ADMIN.md#resource-fields))      |

## Django Models

Django manages tables for users, groups, permissions, and migration history. The [EER diagram](#eer-diagram) shows `auth_user` because it is the target of the `pending_change.author_id` foreign key. See the [Django authentication documentation](https://docs.djangoproject.com/en/5.2/topics/auth/default/) for details on users, groups, and permissions.
