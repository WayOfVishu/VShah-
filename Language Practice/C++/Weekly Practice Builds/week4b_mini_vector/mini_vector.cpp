#include "mini_vector.h"

// Use new[] and delete[] here, so you feel what std::vector does for you.

MiniVector::~MiniVector()
{
    // TODO: free the array.
}

MiniVector::MiniVector(const MiniVector& other)
{
    // TODO: allocate your own array, then copy the values across.
    //       What would happen if you only copied the pointer?
}

MiniVector& MiniVector::operator=(const MiniVector& other)
{
    // TODO: like the copy constructor, but this object may already own an
    //       array. Also handle numbers = numbers;
    return *this;
}

void MiniVector::pushBack(int value)
{
    // TODO: if the array is full,
    //   1. allocate a bigger one (doubling works well; mind a capacity of 0)
    //   2. copy the old values into it
    //   3. free the old array
    //   4. update m_data and m_capacity
    // Then store the value and update m_size.
}

int MiniVector::getSize() const
{
    // TODO
    return -1;
}

int MiniVector::getCapacity() const
{
    // TODO
    return -1;
}

int& MiniVector::operator[](int index)
{
    // TODO: assert that index is valid, then return the element.
    //       Delete the placeholder, which only exists so the starter runs.
    static int placeholder{ -1 };
    return placeholder;
}

const int& MiniVector::operator[](int index) const
{
    // TODO: as above.
    static const int placeholder{ -1 };
    return placeholder;
}
